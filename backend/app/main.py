#imports
from fastapi import FastAPI , HTTPException , status , Query , Depends
from pydantic import BaseModel
from datetime import datetime , timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import date

from app.database import Base , engine , get_db
from app.models import FindingDB , RecommendationDB , InvestigationDB
from app.schemas import (
    InvestigationStatusResponse,
    InvestigationStatusUpdate, 
    InvestigationStatus , 
    InvestigationCreate , 
    InvestigationResponse
)

from app.auth import get_current_user
from app.auth import router as auth_router
from app.models import UserDB

import time
from app import analysis
from app.cache import cache_clear , cache_get , cache_set

# Create any missing tables when the app starts.
Base.metadata.create_all(engine)

app = FastAPI(title="AI Ops Decision")
app.include_router(auth_router)



def get_or_404(db:Session,investigation_id:int,user:UserDB) -> InvestigationDB:
    """Find an investigation owned by this user, or stop with a 404 error."""
    row = db.get(InvestigationDB,investigation_id)
    if row is None or row.owner_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"investigation {investigation_id} not found"
            )
    return row
    

@app.get("/health")
def health():
    return {'status':"ok"}


@app.post("/investigations",response_model=InvestigationResponse,status_code=status.HTTP_201_CREATED)
def create_investigation(body:InvestigationCreate,db:Session = Depends(get_db),user:UserDB = Depends(get_current_user)):
    row = InvestigationDB(owner_id = user.id,question=body.question,region = body.region , category=body.category)
    db.add(row) #stages all objects
    db.commit() # saves the changes
    db.refresh(row) # reload it so we have the generated id and timestamp

    return row



@app.get("/investigations", response_model=list[InvestigationResponse])
def list_investigations(
    status_filter: InvestigationStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    user: UserDB = Depends(get_current_user),
):
    query = (
        select(InvestigationDB)
        .where(InvestigationDB.owner_id == user.id)
        .order_by(InvestigationDB.id)
    )

    if status_filter is not None:
        query = query.where(InvestigationDB.status == status_filter.value)

    return db.scalars(query).all()



@app.get('/investigations/{investigation_id}',response_model=InvestigationResponse)
def get_investigation(investigation_id:int,db:Session=Depends(get_db),user:UserDB=Depends(get_current_user)):
    return get_or_404(db,investigation_id,user)



@app.get('/investigations/{investigation_id}/status',response_model=InvestigationStatusResponse)
def get_investigation_status(investigation_id:int,db:Session=Depends(get_db),user:UserDB=Depends(get_current_user)):
    row  = get_or_404(db,investigation_id,user)
    return InvestigationStatusResponse(id=row.id,status=row.status)



@app.patch('/investigations/{investigation_id}/status',response_model=InvestigationStatusResponse)
def update_investigation_status(investigation_id:int,body:InvestigationStatusUpdate,db:Session=Depends(get_db),user:UserDB=Depends(get_current_user)):
    row = get_or_404(db,investigation_id,user)
    row.status = body.status.value
    db.commit()
    return InvestigationStatusResponse(id=row.id,status=row.status)



@app.delete("/investigations/{investigation_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_investigation(investigation_id:int,db:Session=Depends(get_db),user:UserDB=Depends(get_current_user)):
    row = get_or_404(db,investigation_id,user)
    db.delete(row)
    db.commit()





@app.post("/investigations/{investigation_id}/demo-results",response_model=InvestigationResponse)
def add_demo_results(investigation_id:int,db:Session=Depends(get_db),user:UserDB=Depends(get_current_user)):
    row = get_or_404(db,investigation_id,user)
    if row.findings:
        raise HTTPException(status_code=400,detail="findings already exists")

    f1 = FindingDB(
        statement="South Home Decor revenue fell about 19% in October.",
        source_type="data",
        source_ref="sales table",
        date_start=date(2026, 10, 1),
        date_end=date(2026, 10, 31),
    )

    f2 = FindingDB(
        statement="Ceramic Planter Set units fell from 120 to 90 in the South.",
        source_type="data",
        source_ref="sales table",
        date_start=date(2026, 10, 1),
        date_end=date(2026, 10, 31),
    )

    row.findings.extend([f1,f2])
    db.flush()

    row.recommendation = RecommendationDB(
        action="Create task: Restock Ceramic Planter Set in the South region",
        confidence="medium",
        uncertainty="Cannot separate the stockout effect from the paused campaign.",
        finding_ids=[f1.id, f2.id],
    )

    db.commit()
    db.refresh(row)
    return row



# ============================================= Cache ====================================================

@app.get('/analysis/monthly-revenue',dependencies=[Depends(get_current_user)])
def monthly_revenue(
    region:str|None=None,
    category:str|None=None,
    product:str|None=None,
):
    started = time.perf_counter()

    # key that is unique to this question
    key = f"analysis:monthly:{region}:{category}:{product}"

    # cacge hit , return saved answer
    saved = cache_get(key)
    if saved is not None:
        ms = round((time.perf_counter() - started)*1000,1)
        return {'cached':True,'ms':ms,'data':saved}


    df = analysis.load_sales()
    df = analysis.filter_sales(df,region=region,product=product,category=category)
    result = analysis.monthly_change(df)

    #1st month has no pct_change so it provides Null
    #json cant store null so python turns it into None
    result = result.astype(object).where(result.notna(),None)
    data = result.to_dict(orient='records')

    cache_set(key,data)
    ms = round((time.perf_counter()-started)*1000,1)
    return {'cached':False,'ms':ms,'data':data}



@app.get("/analysis/revenue-by-product",dependencies=[Depends(get_current_user)])
def revenue_by_product(region:str):
    started = time.perf_counter()

    key = f"analysis:product:{region}"

    saved = cache_get(key)
    if saved is not None:
        ms = round((time.perf_counter()-started)*1000,1)
        return {'cached':True,'ms':ms,'data':saved}

    
    df = analysis.load_sales()
    df = analysis.filter_sales(df,region=region)
    result = analysis.revenue_by_product(df)

    data = result.to_dict(orient='records')

    cache_set(key,data)
    ms = round((time.perf_counter()-started)*1000,1)
    return {'cached':False,'ms':ms,'data':data}



@app.delete('/analysis/cache',dependencies=[Depends(get_current_user)])
def clear_analysis_cache():
    return {'delete_keys':cache_clear()}