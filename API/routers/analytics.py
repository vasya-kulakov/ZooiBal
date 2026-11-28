from datetime import date
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from .depends_to_payment import _select_rows
from API.schemas.analytics import (
    AccrualRemittanceResponse,
    AnalyticsVisitResponse,
    DepartmentPopularityResponse,
    EstablishmentFinanceResponse,
    ServiceReceiptAnalyticsResponse,
    ZooReceiptAnalyticsResponse,
    Enumparty_type
)
from Database.db_conn import get_session
from Database.models import DepartmentType, PaymentStatus


router = APIRouter(prefix="/analytics", tags=["Аналитика"])





@router.get("/visits", response_model=list[AnalyticsVisitResponse])
async def get_visit_analytics(
    party_type: Enumparty_type | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if party_type is not None:
        filters.append("party_type = :party_type")
        params["party_type"] = party_type.value 

    if date_from is not None:
        filters.append("started_at::date >= :date_from")
        params["date_from"] = date_from

    if date_to is not None:
        filters.append("started_at::date <= :date_to")
        params["date_to"] = date_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT session_id, party_id, party_type, visitor_name, group_name,
                   started_at, ended_at, duration_minutes
            FROM v_visit_sessions
            {where_clause}
            ORDER BY started_at DESC, session_id DESC
        """,
        params,
    )


@router.get(
    "/departments/popularity",
    response_model=list[DepartmentPopularityResponse],
)
async def get_department_popularity(
    department_id: int | None = None,
    department_type: DepartmentType | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if department_id is not None:
        filters.append("department_id = :department_id")
        params["department_id"] = department_id

    if department_type is not None:
        filters.append("department_type = :department_type")
        params["department_type"] = department_type.value

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT department_id, department_name, department_type,
                   building_name, visit_count, unique_session_count,
                   total_duration_minutes
            FROM v_department_popularity
            {where_clause}
            ORDER BY visit_count DESC, department_id
        """,
        params,
    )


@router.get(
    "/service-receipts",
    response_model=list[ServiceReceiptAnalyticsResponse],
)
async def get_service_receipt_analytics(
    establishment_id: int | None = None,
    visit_session_id: int | None = None,
    catalog_item_id: int | None = None,
    payment_status: PaymentStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if establishment_id is not None:
        filters.append("establishment_id = :establishment_id")
        params["establishment_id"] = establishment_id

    if visit_session_id is not None:
        filters.append("visit_session_id = :visit_session_id")
        params["visit_session_id"] = visit_session_id

    if catalog_item_id is not None:
        filters.append("catalog_item_id = :catalog_item_id")
        params["catalog_item_id"] = catalog_item_id

    if payment_status is not None:
        filters.append("payment_status = :payment_status")
        params["payment_status"] = payment_status.value

    if date_from is not None:
        filters.append("issued_at::date >= :date_from")
        params["date_from"] = date_from

    if date_to is not None:
        filters.append("issued_at::date <= :date_to")
        params["date_to"] = date_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT service_receipt_id, establishment_id, establishment_name,
                   visit_session_id, issued_at, payment_status, paid_at,
                   receipt_total_amount, line_number, catalog_item_id,
                   item_name, item_type, quantity, unit_price, line_total
            FROM v_service_receipt_details
            {where_clause}
            ORDER BY issued_at DESC, service_receipt_id DESC, line_number
        """,
        params,
    )


@router.get(
    "/zoo-receipts",
    response_model=list[ZooReceiptAnalyticsResponse],
)
async def get_zoo_receipt_analytics(
    session_id: int | None = None,
    party_id: str | None = None,
    payment_status: PaymentStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if session_id is not None:
        filters.append("session_id = :session_id")
        params["session_id"] = session_id

    if party_id is not None:
        filters.append("party_id = :party_id")
        params["party_id"] = party_id

    if payment_status is not None:
        filters.append("payment_status = :payment_status")
        params["payment_status"] = payment_status.value

    if date_from is not None:
        filters.append("issued_at::date >= :date_from")
        params["date_from"] = date_from

    if date_to is not None:
        filters.append("issued_at::date <= :date_to")
        params["date_to"] = date_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT zoo_receipt_id, session_id, party_id, party_type,
                   visitor_name, group_name, started_at, ended_at, issued_at,
                   duration_minutes, tariff_id, tariff_name, tariff_amount,
                   service_amount, discount_amount, total_amount,
                   payment_status, included_service_receipt_count,
                   included_service_receipt_ids, applied_discounts
            FROM v_zoo_receipt_details
            {where_clause}
            ORDER BY issued_at DESC, zoo_receipt_id DESC
        """,
        params,
    )


@router.get(
    "/establishment-finances",
    response_model=list[EstablishmentFinanceResponse],
)
async def get_establishment_finances(
    establishment_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if establishment_id is not None:
        filters.append("establishment_id = :establishment_id")
        params["establishment_id"] = establishment_id

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT establishment_id, establishment_name, paid_receipt_count,
                   paid_revenue, completed_refund_count, refunded_amount,
                   net_revenue
            FROM v_establishment_finances
            {where_clause}
            ORDER BY establishment_id
        """,
        params,
    )


@router.get(
    "/accrual-remittances",
    response_model=list[AccrualRemittanceResponse],
)
async def get_accrual_remittances(
    establishment_id: int | None = None,
    accrual_id: int | None = None,
    period_from: date | None = None,
    period_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if establishment_id is not None:
        filters.append("establishment_id = :establishment_id")
        params["establishment_id"] = establishment_id

    if accrual_id is not None:
        filters.append("accrual_id = :accrual_id")
        params["accrual_id"] = accrual_id

    if period_from is not None:
        filters.append("period_end >= :period_from")
        params["period_from"] = period_from

    if period_to is not None:
        filters.append("period_start <= :period_to")
        params["period_to"] = period_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return await _select_rows(
        session,
        f"""
            SELECT accrual_id, establishment_id, establishment_name,
                   period_start, period_end, accrued_at, revenue_amount,
                   accrual_amount, remittance_count, remitted_amount,
                   outstanding_amount
            FROM v_accrual_remittances
            {where_clause}
            ORDER BY period_start DESC, accrual_id DESC
        """,
        params,
    )