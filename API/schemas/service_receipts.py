from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from Database.models import CatalogItemType, PaymentStatus


class ServiceReceiptCreate(BaseModel):
    establishment_id: int = Field(gt=0)
    visit_session_id: int = Field(gt=0)


class ServiceReceiptResponse(BaseModel):
    service_receipt_id: int
    establishment_id: int
    visit_session_id: int
    issued_at: datetime
    payment_status: PaymentStatus
    total_amount: Decimal
    paid_at: datetime | None


class ServiceReceiptItemCreate(BaseModel):
    catalog_item_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=3)


class ServiceReceiptItemUpdate(BaseModel):
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=3)


class ServiceReceiptItemResponse(BaseModel):
    service_receipt_id: int
    line_number: int
    catalog_item_id: int
    item_name: str
    item_type: CatalogItemType
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


class ServiceReceiptDetailResponse(ServiceReceiptResponse):
    items: list[ServiceReceiptItemResponse] = Field(default_factory=list)