from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func


class DepartmentVisitCreate(BaseModel):
    session_id: int = Field(..., description="ID of the visit session")
    department_id: int = Field(..., description="ID of the department")


class DepartmentVisitResponse(BaseModel):
    department_visit_id: int
    session_id: int
    department_id: int
    entered_at: datetime
    exited_at: datetime | None


