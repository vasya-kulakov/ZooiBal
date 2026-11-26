from pydantic import BaseModel, Field
from enum import Enum

class type_of_department(Enum):
    technical = "technical"
    service = "service"
    animal = "animal"


class DepartmentCreate(BaseModel):
    building_id: int = Field(..., example=1, )
    name: str = Field(..., example="Отдел технического обслуживания")
    department_type: type_of_department = Field(..., example="technical")


class DepartmentUpdate(BaseModel):
    building_id: int | None = Field(None, example=1)
    name: str | None = Field(None, example="Отдел технического обслуживания")
    department_type: type_of_department | None = Field(None, example="technical")

class DepartmentResponse(BaseModel):
    department_id: int = Field(..., example=1, description="ID of the department")
    building_id: int = Field(..., example=1, description="ID of the building")
    name: str = Field(..., example="Отдел технического обслуживания", description="Name of the department")
    department_type: type_of_department = Field(..., example="technical", description="Type of the department")

class DepartmentChiefUpdate(BaseModel):
    department_id: int = Field(..., example=1, description="ID of the department")
    employee_id: int | None = Field(None, example=1, description="ID of the chief employee for the department")


