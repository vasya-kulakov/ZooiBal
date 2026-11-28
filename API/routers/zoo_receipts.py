from datetime import date
from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from .depends_to_payment import _execute_and_commit_zoo_receipt, _get_receipt
from API.schemas.zoo_receipts import (
    ReceiptDiscountCreate,
    ReceiptDiscountResponse,
    ZooReceiptCreate,
    ZooReceiptResponse,
)
from Database.db_conn import get_session
from Database.models import DiscountType, PaymentStatus


router = APIRouter(prefix="/zoo-receipts", tags=["Чеки посещений"])


@router.get("", response_model=list[ZooReceiptResponse])
async def get_zoo_receipts(
    payment_status: PaymentStatus | None = None,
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

    result = await session.execute(
        text(f"""
            SELECT DISTINCT
                   zoo_receipt_id,
                   session_id,
                   party_id,
                   party_type,
                   visitor_name,
                   group_name,
                   started_at,
                   ended_at,
                   issued_at,
                   duration_minutes,
                   tariff_id,
                   tariff_name,
                   tariff_amount,
                   service_amount,
                   discount_amount,
                   total_amount,
                   payment_status,
                   included_service_receipt_count,
                   included_service_receipt_ids,
                   applied_discounts
            FROM v_zoo_receipt_details
            {where_clause}
            ORDER BY issued_at DESC, zoo_receipt_id DESC
        """),
        params,
    )
    return [dict(row) for row in result.mappings().all()]


@router.get(
    "/{receipt_id}",
    response_model=ZooReceiptResponse,
)
async def get_zoo_receipt(
    receipt_id: int,
    session: AsyncSession = Depends(get_session),
):
    return await _get_receipt(receipt_id, session)


@router.post(
    "",
    status_code=201,
    response_model=ZooReceiptResponse,
)
async def create_zoo_receipt(
    receipt: ZooReceiptCreate,
    session: AsyncSession = Depends(get_session),
):
    visit_result = await session.execute(
        text("""
            SELECT duration_minutes, ended_at
            FROM visit_session
            WHERE session_id = :session_id
        """),
        {"session_id": receipt.session_id},
    )
    visit = visit_result.mappings().first()

    if visit is None:
        raise HTTPException(status_code=404, detail="Посещение не найдено")
    if visit["ended_at"] is None or visit["duration_minutes"] is None:
        raise HTTPException(
            status_code=409,
            detail="Чек можно создать только для завершённого посещения",
        )

    created = await _execute_and_commit_zoo_receipt(
        session,
        """
            INSERT INTO zoo_receipt (
                session_id,
                duration_minutes,
                tariff_id,
                tariff_amount,
                service_amount,
                discount_amount,
                total_amount
            )
            VALUES (
                :session_id,
                :duration_minutes,
                :tariff_id,
                0,
                0,
                0,
                0
            )
            RETURNING zoo_receipt_id
        """,
        {
            "session_id": receipt.session_id,
            "duration_minutes": visit["duration_minutes"],
            "tariff_id": receipt.tariff_id,
        },
    )
    if created is None:
        raise HTTPException(status_code=500, detail="Не удалось создать чек")

    return await _get_receipt(created["zoo_receipt_id"], session)


@router.get(
    "/{receipt_id}/discounts",
    response_model=list[ReceiptDiscountResponse],
)
async def get_receipt_discounts(
    receipt_id: int,
    session: AsyncSession = Depends(get_session),
):
    receipt = await session.execute(
        text("""
            SELECT 1
            FROM zoo_receipt
            WHERE zoo_receipt_id = :receipt_id
        """),
        {"receipt_id": receipt_id},
    )
    if receipt.first() is None:
        raise HTTPException(status_code=404, detail="Чек посещения не найден")

    result = await session.execute(
        text("""
            SELECT zoo_receipt_id, discount_type, discount_percent
            FROM receipt_discount
            WHERE zoo_receipt_id = :receipt_id
            ORDER BY discount_type
        """),
        {"receipt_id": receipt_id},
    )
    return [dict(row) for row in result.mappings().all()]


@router.post(
    "/{receipt_id}/discounts",
    status_code=201,
    response_model=ReceiptDiscountResponse,
)
async def add_receipt_discount(
    receipt_id: int,
    discount: ReceiptDiscountCreate,
    session: AsyncSession = Depends(get_session),
):
    # Проценты фиксированы правилами скидок; клиент передаёт только тип.
    created = await _execute_and_commit_zoo_receipt(
        session,
        """
            INSERT INTO receipt_discount (
                zoo_receipt_id,
                discount_type,
                discount_percent
            )
            VALUES (
                :receipt_id,
                CAST(:discount_type AS discount_type),
                CASE CAST(:discount_type AS discount_type)
                    WHEN 'birthday'::discount_type THEN 10.00
                    WHEN 'group_visit'::discount_type THEN 25.00
                    WHEN 'receipt_threshold'::discount_type THEN 10.00
                END
            )
            RETURNING zoo_receipt_id, discount_type, discount_percent
        """,
        {
            "receipt_id": receipt_id,
            "discount_type": discount.discount_type.value,
        },
    )
    if created is None:
        raise HTTPException(status_code=500, detail="Не удалось добавить скидку")
    return created


@router.delete(
    "/{receipt_id}/discounts/{discount_type}",
    status_code=204,
)
async def delete_receipt_discount(
    receipt_id: int,
    discount_type: DiscountType,
    session: AsyncSession = Depends(get_session),
):
    deleted = await _execute_and_commit_zoo_receipt(
        session,
        """
            DELETE FROM receipt_discount
            WHERE zoo_receipt_id = :receipt_id
              AND discount_type = CAST(:discount_type AS discount_type)
            RETURNING zoo_receipt_id
        """,
        {
            "receipt_id": receipt_id,
            "discount_type": discount_type.value,
        },
    )
    if deleted is None:
        raise HTTPException(status_code=404, detail="Скидка не найдена в этом чеке")
    return None


@router.post(
    "/{receipt_id}/pay",
    response_model=ZooReceiptResponse,
)
async def pay_zoo_receipt(
    receipt_id: int,
    session: AsyncSession = Depends(get_session),
):
    current = await session.execute(
        text("""
            SELECT payment_status
            FROM zoo_receipt
            WHERE zoo_receipt_id = :receipt_id
        """),
        {"receipt_id": receipt_id},
    )
    payment_status = current.scalar_one_or_none()

    if payment_status is None:
        raise HTTPException(status_code=404, detail="Чек посещения не найден")
    if payment_status == PaymentStatus.PAID or payment_status == PaymentStatus.PAID.value:
        raise HTTPException(status_code=409, detail="Чек уже оплачен")

    updated = await _execute_and_commit_zoo_receipt(
        session,
        """
            UPDATE zoo_receipt
            SET payment_status = 'paid'
            WHERE zoo_receipt_id = :receipt_id
              AND payment_status = 'unpaid'
            RETURNING zoo_receipt_id
        """,
        {"receipt_id": receipt_id},
    )
    if updated is None:
        raise HTTPException(
            status_code=409,
            detail="Чек уже оплачен или не находится в статусе unpaid",
        )

    return await _get_receipt(receipt_id, session)