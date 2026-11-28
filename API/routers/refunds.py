from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from .depends_to_payment import _execute_and_commit, _get_refund_detail
from API.schemas.refunds import (
    ServiceRefundCreate,
    ServiceRefundDetailResponse,
    ServiceRefundResponse,
    ServiceRefundUpdate,
    ServiceRefundReceiptItemResponse,
)
from Database.db_conn import get_session
from Database.models import RefundStatus


router = APIRouter(prefix="/refunds", tags=["Возвраты"])



@router.get("", response_model=list[ServiceRefundResponse])
async def get_refunds(
    status: RefundStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    if date_from is not None and date_to is not None and date_from > date_to:
        raise HTTPException(
            status_code=422,
            detail="date_from не может быть позже date_to",
        )

    filters = []
    params: dict[str, Any] = {}

    if status is not None:
        filters.append("status = :status")
        params["status"] = status.value

    if date_from is not None:
        filters.append("requested_at::date >= :date_from")
        params["date_from"] = date_from

    if date_to is not None:
        filters.append("requested_at::date <= :date_to")
        params["date_to"] = date_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    result = await session.execute(
        text(f"""
            SELECT refund_id,
                   service_receipt_id,
                   requested_at,
                   amount,
                   status,
                   processed_at,
                   reason,
                   reference_number
            FROM service_refund
            {where_clause}
            ORDER BY requested_at DESC, refund_id DESC
        """),
        params,
    )
    return [dict(row) for row in result.mappings().all()]


@router.get(
    "/{refund_id}",
    response_model=ServiceRefundDetailResponse,
)
async def get_refund(
    refund_id: int,
    session: AsyncSession = Depends(get_session),
):
    return await _get_refund_detail(refund_id, session)


@router.post(
    "",
    status_code=201,
    response_model=ServiceRefundResponse,
)
async def create_refund(
    refund: ServiceRefundCreate,
    session: AsyncSession = Depends(get_session),
):
    created = await _execute_and_commit(
        session,
        """
            INSERT INTO service_refund (
                service_receipt_id,
                amount,
                reason,
                reference_number
            )
            VALUES (
                :service_receipt_id,
                :amount,
                :reason,
                :reference_number
            )
            RETURNING refund_id,
                      service_receipt_id,
                      requested_at,
                      amount,
                      status,
                      processed_at,
                      reason,
                      reference_number
        """,
        refund.model_dump(),
    )
    if created is None:
        raise HTTPException(status_code=500, detail="Не удалось оформить возврат")
    return created


@router.patch(
    "/{refund_id}",
    response_model=ServiceRefundResponse,
)
async def update_refund(
    refund_id: int,
    update: ServiceRefundUpdate,
    session: AsyncSession = Depends(get_session),
):
    updated = await _execute_and_commit(
        session,
        """
            UPDATE service_refund
            SET status = :status,
                processed_at = COALESCE(:processed_at, processed_at)
            WHERE refund_id = :refund_id
            RETURNING refund_id,
                      service_receipt_id,
                      requested_at,
                      amount,
                      status,
                      processed_at,
                      reason,
                      reference_number
        """,
        {
            "refund_id": refund_id,
            "status": update.status.value,
            "processed_at": update.processed_at,
        },
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Возврат не найден")
    return updated