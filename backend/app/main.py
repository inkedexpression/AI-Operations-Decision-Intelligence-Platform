from fastapi import FastAPI , HTTPException , status , Query
from pydantic import BaseModel
from datetime import datetime , timezone

from app.schemas import (
    InvestigationStatusResponse,
    InvestigationStatusUpdate, 
    InvestigationStatus , 
    InvestigationCreate , 
    InvestigationResponse
)

app = FastAPI(title="AI Ops Decision")


investigations : dict[int , InvestigationResponse] = {}

def get_or_404(investigation_id:int) -> InvestigationResponse:
    """find and investigation or return 404 error"""
    investigation = investigations.get(investigation_id)

    if investigation is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            response = f"Investigation {investigation_id} is not found",
        )
    return investigation



@app.get("/health")
def health():
    return {'status':"ok"}

@app.post("/investigation",response_model=InvestigationResponse,status_code=status.HTTP_201_CREATED)
def create_investigation(body:InvestigationCreate):
    new_id = len(investigations) + 1
    investigation = InvestigationResponse(
        id = new_id,
        question=body.question,
        region=body.region,
        category=body.category,
        status=InvestigationStatus.PENDING,
        created_at=datetime.now(timezone.utc)
    )

    investigations[new_id] = investigation
    return investigation

@app.get('/investigations',response_model=list[InvestigationResponse])
def list_investigations(status_filter:InvestigationStatus | None = Query(default=None , alias="status")):
    result = list(investigations.values())
    if status_filter is not None:
        result = [inv for inv in result if inv.status == status_filter]
    return result

@app.get('/investigations/{investigation_id}',response_model=InvestigationResponse)
def get_investigation(investigation_id:int):
    return get_or_404(investigation_id)

@app.get('/investigations/{investigation_id}/status',response_model=InvestigationStatusResponse)
def get_investigation_status(investigation_id:int):
    investigation = get_or_404(investigation_id)
    return InvestigationStatusResponse(
        id=investigation.id , 
        status=investigation.status
    )

@app.patch('/investigations/{investigation_id}/status',response_model=InvestigationStatusResponse)
def update_investigation_status(investigation_id:int,body:InvestigationStatusUpdate):
    investigation = get_or_404(investigation_id)
    investigation.status = body.status
    return InvestigationStatusResponse(
        id=investigation.id ,
        status=investigation.status
    )

