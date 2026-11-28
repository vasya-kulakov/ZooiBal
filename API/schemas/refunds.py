from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from Database.models import CatalogItemType, PaymentStatus, RefundStatus


class ServiceRefundCreate(BaseModel):
    service_receipt_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    reason: str | None = None
    reference_number: str | None = Field(default=None, max_length=100)


class ServiceRefundUpdate(BaseModel):
    status: RefundStatus
    processed_at: datetime | None = None


class ServiceRefundResponse(BaseModel):
    refund_id: int
    service_receipt_id: int
    requested_at: datetime
    amount: Decimal
    status: RefundStatus
    processed_at: datetime | None
    reason: str | None
    reference_number: str | None


class ServiceRefundReceiptItemResponse(BaseModel):
    line_number: int
    catalog_item_id: int
    item_name: str
    item_type: CatalogItemType
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


class ServiceRefundReceiptResponse(BaseModel):
    service_receipt_id: int
    establishment_id: int
    visit_session_id: int
    issued_at: datetime
    payment_status: PaymentStatus
    paid_at: datetime | None
    total_amount: Decimal
    items: list[ServiceRefundReceiptItemResponse] = Field(default_factory=list)


class ServiceRefundDetailResponse(ServiceRefundResponse):
    receipt: ServiceRefundReceiptResponse