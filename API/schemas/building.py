from pydantic import BaseModel, Field


class BuildingCreate(BaseModel):
    name: str = Field(..., example="Главное здание тех. обслуживания")
    address: str | None = Field(None, example="ул. Примерная, д. 1")
    description: str | None = Field(None, example="Описание здания")


class BuildingDepartmentResponse(BaseModel):
    building_id: int = Field(..., example=1, description="ID of the building")
    name: str = Field(..., example="Главное здание тех. обслуживания", description="Name of the department")
    address: str | None = Field(None, example="ул. Примерная, д. 1", description="Address of the building")
    description: str | None = Field(None, example="Описание здания", description="Description of the building")