from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any
from fastapi import Depends, HTTPException, Response

async def _execute_and_commit(
    session: AsyncSession,
    query: str,
    params: dict[str, Any],
) -> dict[str, Any] | None:
    try:
        result = await session.execute(text(query), params)
        row = result.mappings().first()
        await session.commit()
        return dict(row) if row is not None else None
    except DBAPIError as exc:
        await session.rollback()
        sqlstate = (
            getattr(exc.orig, "sqlstate", None)
            or getattr(exc.orig, "pgcode", None)
        )
        if sqlstate == "P0001":
            raise HTTPException(
                status_code=409,
                detail=f"Операция запрещена бизнес-правилами базы данных - {str(exc.orig)}",
            ) from exc
        if sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail="Такая позиция уже есть в чеке",
            ) from exc
        raise


async def _get_receipt_detail(
    receipt_id: int,
    session: AsyncSession,
) -> dict[str, Any]:
    result = await session.execute(
        text("""
            SELECT DISTINCT
                   service_receipt_id,
                   establishment_id,
                   visit_session_id,
                   issued_at,
                   payment_status,
                   receipt_total_amount AS total_amount,
                   paid_at
            FROM v_service_receipt_details
            WHERE service_receipt_id = :receipt_id
        """),
        {"receipt_id": receipt_id},
    )
    receipt = result.mappings().first()

    # Чек без позиций может отсутствовать во view, поэтому проверяем его в базовой таблице.
    if receipt is None:
        result = await session.execute(
            text("""
                SELECT service_receipt_id, establishment_id, visit_session_id,
                       issued_at, payment_status, total_amount, paid_at
                FROM service_receipt
                WHERE service_receipt_id = :receipt_id
            """),
            {"receipt_id": receipt_id},
        )
        receipt = result.mappings().first()

    if receipt is None:
        raise HTTPException(status_code=404, detail="Сервисный чек не найден")

    items_result = await session.execute(
        text("""
            SELECT service_receipt_id,
                   line_number,
                   catalog_item_id,
                   item_name,
                   item_type,
                   quantity,
                   unit_price,
                   line_total
            FROM v_service_receipt_details
            WHERE service_receipt_id = :receipt_id
              AND line_number IS NOT NULL
            ORDER BY line_number
        """),
        {"receipt_id": receipt_id},
    )

    return {
        **dict(receipt),
        "items": [dict(item) for item in items_result.mappings().all()],
    }


async def _get_item_response(
    receipt_id: int,
    line_number: int,
    session: AsyncSession,
) -> dict[str, Any]:
    result = await session.execute(
        text("""
            SELECT service_receipt_id,
                   line_number,
                   catalog_item_id,
                   item_name,
                   item_type,
                   quantity,
                   unit_price,
                   line_total
            FROM v_service_receipt_details
            WHERE service_receipt_id = :receipt_id
              AND line_number = :line_number
        """),
        {"receipt_id": receipt_id, "line_number": line_number},
    )
    item = result.mappings().first()
    if item is None:
        raise HTTPException(status_code=404, detail="Позиция чека не найдена")
    return dict(item)