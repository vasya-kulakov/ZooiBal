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
    unit_price: int = Field(..., default=0.00, description='price')
    is_available: bool = Field(..., default=True)


class EstablishmentCatalogUpdate(BaseModel):
    establishment_id: int = Field(..., description='ID est to create a position')
    catalog_item_id: int = Field(..., description='ID item')
    unit_price: int = Field(..., default=0.00, description='price')
    is_available: bool = Field(..., default=True)

class EnumItemType(Enum):
    product = 'product'
    service = 'service'

class EstablishmentCatalogResponse(BaseModel):
    establishment_id: int
    establishment_name: str
    establishment_address: str | None
    phone: str | None
    establishment_is_active: bool
    department_id: int
    department_name: str
    building_name: str
    catalog_item_id: int
    item_name: str
    item_type: EnumItemType
    item_is_active: bool
    unit_price: float
    is_available: bool
    product_description: str | None 
    service_description: str | None 
    duration_minutes: str | None



class CatalogItemCreate(BaseModel):
    name: str = Field(..., description='Name')
    item_type: EnumItemType
    decription: str = Field(..., description='Описание предмета')
    duration_minutes: int | None = Field(..., description='Длительность услуги (если это услуга)')

class CatalogItemResponse(BaseModel):
    catalog_item_id: int
    item_type: EnumItemType
    name: int
    description: str 
    duration_minutes: int | None
    is_active: bool 



