from datetime import date , datetime , timezone
from typing import Optional

from app.schemas import InvestigationStatus
from app.database import Base

from sqlalchemy import JSON , Date , DateTime, ForeignKey , String , Text
from sqlalchemy.orm import Mapped , mapped_column, relationship

class InvestigationDB(Base):
    __tablename__ = "investigations"

    id : Mapped[int] = mapped_column(primary_key=True)
    owner_id : Mapped[int] = mapped_column(ForeignKey("users.id"))
    question : Mapped[str] = mapped_column(Text)
    region : Mapped[str | None] = mapped_column(String,default=None)
    category : Mapped[str | None] = mapped_column(String , default=None)
    status : Mapped[str] = mapped_column(String,default=InvestigationStatus.PENDING.value)

    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
    
    findings : Mapped[list["FindingDB"]] = relationship(
        back_populates='investigation' ,cascade="all,delete-orphan"
    )

    recommendation : Mapped[Optional['RecommendationDB']] = relationship(
        back_populates='investigation' , uselist=False,cascade="all , delete-orphan"
    )


class FindingDB(Base):
    __tablename__ = "findings"

    id:Mapped[int] = mapped_column(primary_key=True)
    investigation_id:Mapped[int] = mapped_column(ForeignKey("investigations.id"))
    statement:Mapped[str] = mapped_column(Text)
    source_type:Mapped[str] = mapped_column(String)
    source_ref:Mapped[str] = mapped_column(String)
    date_start:Mapped[date | None] = mapped_column(Date,default=None)
    date_end:Mapped[date | None] = mapped_column(Date,default=None)
    supported:Mapped[bool] = mapped_column(default=True)

    investigation : Mapped['InvestigationDB'] = relationship(back_populates='findings')

    @property
    def date_range(self):
        """The API expects a {start, end} object, so build it from the two columns."""
        if self.date_start and self.date_end:
            return {"start":self.date_start,"end":self.date_end}
        return None

class RecommendationDB(Base):
    __tablename__ = "recommendations"

    id:Mapped[int] = mapped_column(primary_key=True)
    investigation_id:Mapped[int] = mapped_column(ForeignKey("investigations.id"))
    action:Mapped[str] = mapped_column(Text)
    confidence:Mapped[str] = mapped_column(String)
    uncertainty:Mapped[str] = mapped_column(Text)
    finding_ids:Mapped[list[int]] = mapped_column(JSON)
    investigation:Mapped['InvestigationDB'] = relationship(back_populates='recommendation')


# ====================================== Authentication =============================================

class UserDB(Base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)
    email : Mapped[str] = mapped_column(String,unique=True,index=True)
    hashed_password : Mapped[str] = mapped_column(String)
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

