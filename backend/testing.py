from app.schemas import (
    InvestigationCreate,
    InvestigationResponse,
    InvestigationStatus,
    InvestigationStatusResponse,
    InvestigationStatusUpdate
)

from fastapi import FastAPI , status , Query , HTTPException
from pydantic import BaseModel
from datetime import datetime , timezone

app = FastAPI(title="testing-platform")

investigations : dict[int,InvestigationResponse] = {}

def get_or_404(investigation_id:int) -> InvestigationResponse:
    "fetch all the investigation orelse return error 404"

    investigation = investigations.get(investigation_id)

    if investigation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= f"investigations {investigation_id} not found"
        )
    return investigation


@app.post("/investigation",response_model=InvestigationResponse,status_code=status.HTTP_201_CREATED)
def create_investigation(body:InvestigationCreate):
    new_id = len(investigations) + 1
    investigation =  InvestigationResponse(
        id = new_id,
        question = body.question,
        region=body.region,
        category=body.category,
        created_at=datetime.now(timezone.utc),
        status=InvestigationStatus.PENDING

    )

    investigations[new_id] = investigation
    return investigation

@app.get("/investigation",response_model=list[InvestigationResponse])
def list_investigation(status_filter:InvestigationStatus | None = Query(default=None,alias="status")):
    result = list(investigations.values())
    if status_filter is not None:
        return [inv for inv in result if inv.status == status_filter]
    return result

@app.get("/investigation/{investigation_id}",response_model=InvestigationResponse)
def get_investigation(investigation_id:int):
    return get_or_404(investigation_id)

@app.get("/investigation/{investigation_id}/status",response_model=InvestigationStatusResponse)
def get_investigation_status(investigation_id:int):
    investigation = get_or_404(investigation_id)

    return InvestigationStatusResponse(
        id = investigation.id,
        status = investigation.status
    )
    
@app.patch("/investigation/{investigation_id}/status",response_model=InvestigationStatusResponse)
def update_investigation_status(investigation_id:int,body:InvestigationStatusUpdate):
    investigation = get_or_404(investigation_id)
    investigation.status = body.status
    return InvestigationStatusResponse(
        id = investigation.id,
        status=investigation.status
    )