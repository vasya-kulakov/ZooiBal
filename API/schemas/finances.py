from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class AccrualCreate(BaseModel):
    establishment_id: int = Field(gt=0)
    period_start: date
    period_end: date


class AccrualResponse(BaseModel):
    accrual_id: int
    establishment_id: int
    establishment_name: str
    period_start: date
    period_end: date
    accrued_at: datetime
    revenue_amount: Decimal
    accrual_amount: Decimal
    remittance_count: int
    remitted_amount: Decimal
    outstanding_amount: Decimal


class RemittanceCreate(BaseModel):
    accrual_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    reference_number: str | None = Field(default=None, max_length=100)


class RemittanceResponse(BaseModel):
    remittance_id: int
    accrual_id: int
    remitted_at: datetime
    amount: Decimal
    reference_number: str | None