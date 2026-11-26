from pydantic import Field, BaseModel
from datetime import datetime


from enum import Enum
class EmployeeSpecializationCreateResponse(BaseModel):
    employee_id: int = Field(..., example=1, description="ID of the employee to specialize in")


class EmployeeCreate(BaseModel):
    first_name: str = Field(..., example="John")
    last_name: str = Field(..., example="Doe")
    middle_name: str | None = Field(None, example="Michael")
    phone: str | None = Field(None, example="+15555555555")
    email: str | None = Field(None, example="example@example.com")
    hire_date: datetime | None = Field(None, example="2023-01-01")
    salary: int = Field(..., example=50000)


class EmployeeUpdate(BaseModel):
    first_name: str | None = Field(None, example="John")
    last_name: str | None = Field(None, example="Doe")
    middle_name: str | None = Field(None, example="Michael")
    phone: str | None = Field(None, example="+15555555555")
    email: str | None = Field(None, example="example@example.com")
    salary: int | None = Field(None, example=100)


class EmployeeResponse(BaseModel):
    employee_id: int = Field(..., example=1, description="ID of the employee")
    first_name: str = Field(..., example="John")
    last_name: str = Field(..., example="Doe")
    middle_name: str | None = Field(None, example="Michael")
    phone: str | None = Field(None, example="+15555555555")
    email: str | None = Field(None, example="example@example.com")
    hire_date: datetime | None = Field(None, example="2023-01-01")
    salary: int = Field(..., example=50000)
    is_active: bool = Field(..., example=True, description="Indicates if the employee is active")
    specialization: SpecializationList = Field(..., example="programmer_employee", description="Specialization of the employee")


class SpecializationList(Enum):
    housekeeping_employee = "housekeeping_employee"
    accountant_employee	= "accountant_employee"
    programmer_employee	= "programmer_employee"
    keeper_employee	= 'keeper_employee'
    analyst_employee = "analyst_employee"
    veterinarian_employee = 'veterinarian_employee'
    controller_employee	= "controller_employee"
    administration_employee = "administration_employee"