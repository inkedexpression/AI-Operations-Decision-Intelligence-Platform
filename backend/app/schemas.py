from typing import Literal
from datetime import date , datetime
from enum import Enum
from pydantic import BaseModel , model_validator , Field , ConfigDict , EmailStr ,field_validator

class InvestigationStatus(str , Enum):
    RUNNING = "running"
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class DateRange(BaseModel):
    start : date
    end : date

    @model_validator(mode="after")
    def check_order(self):
        if self.end < self.start:
            raise ValueError("the end date must be on or after start date ")
        return self

class InvestigationCreate(BaseModel):
    """what the user send to start the investigation"""
    question : str = Field(min_length=10 , max_length=500)
    region : str | None = None
    category : str | None = None
    date_range : DateRange | None = None

class Finding(BaseModel):
    id : int
    statement : str
    source_type : Literal['data','document']
    source_ref : str
    date_range : DateRange | None = None
    supported : bool = True
    model_config = ConfigDict(from_attributes=True) # lets SQLAlchemy read the values from the object's atribute

class Recommendation(BaseModel):
    action : str
    confidence : Literal['low','medium','high']
    uncertainty : str
    finding_ids : list[int] = Field(min_length=1)
    model_config = ConfigDict(from_attributes=True)

class InvestigationResponse(BaseModel):
    id : int
    question : str
    category : str | None = None
    region : str | None = None
    status : InvestigationStatus
    created_at : datetime
    findings : list[Finding] = []
    recommendation : Recommendation | None=None
    model_config = ConfigDict(from_attributes=True)

class InvestigationStatusResponse(BaseModel):
    id: int
    status : InvestigationStatus

class InvestigationStatusUpdate(BaseModel):
    status : InvestigationStatus


# ======================================== Authentication =============================================

class UserCreate(BaseModel):
    email : EmailStr
    password : str = Field(min_length=8,max_length=128)

    @field_validator("password")
    @classmethod
    def password_must_contain_digit(cls,value:str)->str:
        if not any(character.isdigit() for character in value):
            raise ValueError("Password must contain atleast one digit")
        return value


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    email : str

class Token(BaseModel):

    access_token : str
    token_type : str