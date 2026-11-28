from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from .depends_to_payment import (
    _execute_and_commit,
    _get_receipt_detail,
    _get_item_response, 
    )
from API.schemas.service_receipts import (
    ServiceReceiptCreate,
    ServiceReceiptDetailResponse,
    ServiceReceiptItemCreate,
    ServiceReceiptItemResponse,
    ServiceReceiptItemUpdate,
    ServiceReceiptResponse,
)
from Database.db_conn import get_session
from Database.models import PaymentStatus


router = APIRouter(prefix="/service-receipts", tags=["Сервисные чеки"])





@router.get("", response_model=list[ServiceReceiptResponse])
async def get_service_receipts(
    establishment_id: int | None = None,
    payment_status: PaymentStatus | None = None,
    session: AsyncSession = Depends(get_session),
):
    filters = []
    params: dict[str, Any] = {}

    if establishment_id is not None:
        filters.append("establishment_id = :establishment_id")
        params["establishment_id"] = establishment_id

    if payment_status is not None:
        filters.append("payment_status = :payment_status")
        params["payment_status"] = payment_status.value

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    result = await session.execute(
        text(f"""
            SELECT service_receipt_id, establishment_id, visit_session_id,
                   issued_at, payment_status, total_amount, paid_at
            FROM service_receipt
            {where_clause}
            ORDER BY service_receipt_id DESC
        """),
        params,
    )
    return [dict(row) for row in result.mappings().all()]


@router.get(
    "/{receipt_id}",
    response_model=ServiceReceiptDetailResponse,
)
async def get_service_receipt(
    receipt_id: int,
    session: AsyncSession = Depends(get_session),
):
    return await _get_receipt_detail(receipt_id, session)


@router.post(
    "",
    status_code=201,
    response_model=ServiceReceiptResponse,
)
async def create_service_receipt(
    receipt: ServiceReceiptCreate,
    session: AsyncSession = Depends(get_session),
):
    establishment = await session.execute(
        text("""
            SELECT 1
            FROM service_establishment
            WHERE establishment_id = :establishment_id
        """),
        {"establishment_id": receipt.establishment_id},
    )
    if establishment.first() is None:
        raise HTTPException(status_code=404, detail="Учреждение не найдено")

    visit_session = await session.execute(
        text("""
            SELECT 1
            FROM visit_session
            WHERE session_id = :visit_session_id
        """),
        {"visit_session_id": receipt.visit_session_id},
    )
    if visit_session.first() is None:
        raise HTTPException(status_code=404, detail="Сеанс посещения не найден")

    created = await _execute_and_commit(
        session,
        """
            INSERT INTO service_receipt (establishment_id, visit_session_id)
            VALUES (:establishment_id, :visit_session_id)
            RETURNING service_receipt_id, establishment_id, visit_session_id,
                      issued_at, payment_status, total_amount, paid_at
        """,
        receipt.model_dump(),
    )
    if created is None:
        raise HTTPException(status_code=500, detail="Не удалось создать чек")
    return created


@router.post(
    "/{receipt_id}/items",
    status_code=201,
    response_model=ServiceReceiptItemResponse,
)
async def add_service_receipt_item(
    receipt_id: int,
    item: ServiceReceiptItemCreate,
    session: AsyncSession = Depends(get_session),
):
    receipt = await session.execute(
        text("""
            SELECT service_receipt_id
            FROM service_receipt
            WHERE service_receipt_id = :receipt_id
            FOR UPDATE
        """),
        {"receipt_id": receipt_id},
    )
    if receipt.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Сервисный чек не найден")

    catalog_item = await session.execute(
        text("""
            SELECT unit_price
            FROM v_establishment_catalog
            WHERE establishment_id = (
                SELECT establishment_id
                FROM service_receipt
                WHERE service_receipt_id = :receipt_id
            )
              AND catalog_item_id = :catalog_item_id
              AND establishment_is_active = TRUE
              AND item_is_active = TRUE
              AND is_available = TRUE
        """),
        {
            "receipt_id": receipt_id,
            "catalog_item_id": item.catalog_item_id,
        },
    )
    unit_price = catalog_item.scalar_one_or_none()
    if unit_price is None:
        raise HTTPException(
            status_code=404,
            detail="Позиция не найдена или недоступна в этом учреждении",
        )

    next_line = await session.execute(
        text("""
            SELECT COALESCE(MAX(line_number), 0) + 1
            FROM service_receipt_item
            WHERE service_receipt_id = :receipt_id
        """),
        {"receipt_id": receipt_id},
    )
    line_number = next_line.scalar_one()
    line_total = item.quantity * unit_price

    created = await _execute_and_commit(
        session,
        """
            INSERT INTO service_receipt_item (
                service_receipt_id, line_number, catalog_item_id,
                quantity, unit_price, line_total
            )
            VALUES (
                :receipt_id, :line_number, :catalog_item_id,
                :quantity, :unit_price, :line_total
            )
            RETURNING service_receipt_id, line_number
        """,
        {
            "receipt_id": receipt_id,
            "line_number": line_number,
            "catalog_item_id": item.catalog_item_id,
            "quantity": item.quantity,
            "unit_price": unit_price,
            "line_total": line_total,
        },
    )
    if created is None:
        raise HTTPException(status_code=500, detail="Не удалось добавить позицию")

    return await _get_item_response(receipt_id, line_number, session)


@router.patch(
    "/{receipt_id}/items/{item_id}",
    response_model=ServiceReceiptItemResponse,
)
async def update_service_receipt_item(
    receipt_id: int,
    item_id: int,
    update: ServiceReceiptItemUpdate,
    session: AsyncSession = Depends(get_session),
):
    existing = await session.execute(
        text("""
            SELECT unit_price
            FROM v_service_receipt_details
            WHERE service_receipt_id = :receipt_id
              AND line_number = :line_number
            FOR UPDATE
        """),
        {"receipt_id": receipt_id, "line_number": item_id},
    )
    unit_price = existing.scalar_one_or_none()
    if unit_price is None:
        raise HTTPException(status_code=404, detail="Позиция чека не найдена")

    updated = await _execute_and_commit(
        session,
        """
            UPDATE service_receipt_item
            SET quantity = :quantity,
                line_total = :line_total
            WHERE service_receipt_id = :receipt_id
              AND line_number = :line_number
            RETURNING service_receipt_id, line_number
        """,
        {
            "receipt_id": receipt_id,
            "line_number": item_id,
            "quantity": update.quantity,
            "line_total": update.quantity * unit_price,
        },
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Позиция чека не найдена")

    return await _get_item_response(receipt_id, item_id, session)


@router.delete(
    "/{receipt_id}/items/{item_id}",
    status_code=204,
)
async def delete_service_receipt_item(
    receipt_id: int,
    item_id: int,
    session: AsyncSession = Depends(get_session),
):
    deleted = await _execute_and_commit(
        session,
        """
            DELETE FROM service_receipt_item
            WHERE service_receipt_id = :receipt_id
              AND line_number = :line_number
            RETURNING service_receipt_id, line_number
        """,
        {"receipt_id": receipt_id, "line_number": item_id},
    )
    if deleted is None:
        raise HTTPException(status_code=404, detail="Позиция чека не найдена")
    return Response(status_code=204)


@router.post(
    "/{receipt_id}/pay",
    response_model=ServiceReceiptDetailResponse,
)
async def pay_service_receipt(
    receipt_id: int,
    session: AsyncSession = Depends(get_session),
):
    updated = await _execute_and_commit(
        session,
        """
            UPDATE service_receipt
            SET payment_status = 'paid',
                paid_at = CURRENT_TIMESTAMP
            WHERE service_receipt_id = :receipt_id
            RETURNING service_receipt_id
        """,
        {"receipt_id": receipt_id},
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Сервисный чек не найден")

    return await _get_receipt_detail(receipt_id, session)