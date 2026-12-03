from fastapi import FastAPI , HTTPException , status
from pydantic import BaseModel
from datetime import datetime , timezone

from app.schemas import (
    DateRange , 
    Finding , 
    Recommendation , 
    InvestigationStatus , 
    InvestigationCreate , 
    InvestigationResponse
)

app = FastAPI(title="AI Ops Decision")

@app.get("/health")
def health():
    return {'status':"ok"}


@app.post(
    "/investigations",
    response_model=InvestigationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_investigation(body:InvestigationCreate):
    return InvestigationResponse(
        id=1,
        question=body.question,
        status=InvestigationStatus.PENDING,
        created_at=datetime.now(timezone.utc)
    )

@app.get("/investigations/{investigation_id}",response_model=InvestigationResponse)
def get_investigation(investigation_id:int):
    if investigation_id != 1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"investigation {investigation_id} is not found"
        )

    return InvestigationResponse(
        id=1,
        question="why did the sales drop in october",
        status=InvestigationStatus.COMPLETED,
        created_at=datetime.now(timezone.utc),
        findings = [
            Finding(
                id=1,
                statement = "South Home Decor revenue fell about 20% in October.",
                source_type = "data",
                source_ref = "sales.csv",
                date_range = DateRange(start="2026-10-01",end="2026-10-31")
            ),

            Finding(
                id=2,
                statement="Supplier reported a delayed shipment of the Ceramic Planter Set.",
                source_type = "document",
                source_ref = "supplier_delay_email.pdf"
            ),
        ],

        recommendation=Recommendation(
            action = "Create task: Restock Ceramic Planter Set in the South region",
            confidence  = "medium",
            uncertainty = "Cannot separate the stockout effect from the paused campaign.",
            finding_ids = [1,2]
        )
    )