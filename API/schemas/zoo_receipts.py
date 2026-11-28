from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from Database.models import DiscountType, PaymentStatus


class ZooReceiptCreate(BaseModel):
    session_id: int = Field(gt=0)
    tariff_id: int = Field(gt=0)


class ZooReceiptResponse(BaseModel):
    zoo_receipt_id: int
    session_id: int
    party_id: str
    party_type: str
    visitor_name: str | None
    group_name: str | None
    started_at: datetime
    ended_at: datetime
    issued_at: datetime
    duration_minutes: int
    tariff_id: int
    tariff_name: str
    tariff_amount: Decimal
    service_amount: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    payment_status: PaymentStatus
    included_service_receipt_count: int
    included_service_receipt_ids: str | None
    applied_discounts: str | None


class ReceiptDiscountCreate(BaseModel):
    discount_type: DiscountType


class ReceiptDiscountResponse(BaseModel):
    zoo_receipt_id: int
    discount_type: DiscountType
    discount_percent: Decimal