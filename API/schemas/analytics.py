from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel
from Database.models import CatalogItemType, DepartmentType, PaymentStatus

class Enumparty_type(Enum):
    ГРУППОВОЕ = 'Групповое'
    ИНДИВИДУАЛЬНОЕ = 'Индивидуальное'


class AnalyticsVisitResponse(BaseModel):
    session_id: int
    party_id: str
    party_type: str
    visitor_name: str | None
    group_name: str | None
    started_at: datetime
    ended_at: datetime | None
    duration_minutes: int | None


class DepartmentPopularityResponse(BaseModel):
    department_id: int
    department_name: str
    department_type: DepartmentType
    building_name: str | None
    visit_count: int
    unique_session_count: int
    total_duration_minutes: int


class ServiceReceiptAnalyticsResponse(BaseModel):
    service_receipt_id: int
    establishment_id: int
    establishment_name: str | None
    visit_session_id: int
    issued_at: datetime
    payment_status: PaymentStatus
    paid_at: datetime | None
    receipt_total_amount: Decimal
    line_number: int | None
    catalog_item_id: int | None
    item_name: str | None
    item_type: CatalogItemType | None
    quantity: Decimal | None
    unit_price: Decimal | None
    line_total: Decimal | None


class ZooReceiptAnalyticsResponse(BaseModel):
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


class EstablishmentFinanceResponse(BaseModel):
    establishment_id: int
    establishment_name: str
    paid_receipt_count: int
    paid_revenue: Decimal
    completed_refund_count: int
    refunded_amount: Decimal
    net_revenue: Decimal


class AccrualRemittanceResponse(BaseModel):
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