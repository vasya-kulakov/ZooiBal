from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator

class DepartmentVisitCreate(BaseModel):
    session_id: int = Field(..., description="ID of the visit session")
    department_id: int = Field(..., description="ID of the department")
    entered_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    @field_validator("entered_at", mode="after")
    @classmethod
    def ensure_naive_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is not None:
            return v.astimezone(timezone.utc).replace(tzinfo=None)
        return v


class DepartmentVisitResponse(BaseModel):
    department_visit_id: int
    session_id: int
    department_id: int
    entered_at: datetime
    exited_at: datetime | None


