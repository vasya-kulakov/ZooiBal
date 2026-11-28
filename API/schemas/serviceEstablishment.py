from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class ServiceEstablishmentCreate(BaseModel):
    department_id: int = Field(..., description="ID of the department where the service is established")
    name: str = Field(..., description="Name of the service establishment")
    address: str | None = Field(None, description="Address of the service establishment")
    phone: str | None = Field(None, description="Phone number of the service establishment")


class ServiceEstablishmentUpdate(BaseModel):
    department_id: int | None = Field(None, description="ID of the department where the service is established")
    name: str | None = Field(None, description="Name of the service establishment")
    address: str | None = Field(None, description="Address of the service establishment")
    phone: str | None = Field(None, description="Phone number of the service establishment")
    is_active: str | None = Field(None, description='Есть или нет')

class ServiceEstablishmentResponse(BaseModel):
    establishment_id: int = Field(..., description="ID of the service establishment")
    department_id: int = Field(..., description="ID of the department where the service is established")
    name: str = Field(..., description="Name of the service establishment")
    address: str | None = Field(None, description="Address of the service establishment")
    phone: str | None = Field(None, description="Phone number of the service establishment")
    is_active: bool = Field(..., description="Indicates if the service establishment is active")


class EstablishmentCatalogCreate(BaseModel):
    establishment_id: int = Field(..., description='ID est to create a position')
    catalog_item_id: int = Field(..., description='ID item')
    unit_price: int = Field(..., description='price')
    is_available: bool | None = Field(True, description='Доступно ли')


class EstablishmentCatalogUpdate(BaseModel):
    unit_price: int | None = Field(None, description='price')
    is_available: bool | None = Field(None)

class EnumItemType(Enum):
    product = 'product'
    service = 'service'

class EstablishmentCatalogResponse(BaseModel):
    catalog_item_id: int
    item_name: str
    item_type: EnumItemType
    item_is_active: bool
    unit_price: float
    is_available: bool
    description: str | None
    duration_minutes: int | None



class CatalogItemCreate(BaseModel):
    name: str = Field(..., description='Name')
    item_type: EnumItemType
    description: str = Field(..., description='Описание предмета')
    duration_minutes: int | None = Field(None, description='Длительность услуги (если это услуга)')

class CatalogItemResponse(BaseModel):
    catalog_item_id: int
    item_type: EnumItemType
    name: str
    description: str | None
    duration_minutes: int | None
    is_active: bool 



