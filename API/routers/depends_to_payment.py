from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any
from fastapi import Depends, HTTPException, Response


async def _select_rows(
    session: AsyncSession,
    query: str,
    params: dict[str, Any],
) -> list[dict[str, Any]]:
    result = await session.execute(text(query), params)
    return [dict(row) for row in result.mappings().all()]

async def _execute_scalar_and_commit(
    session: AsyncSession,
    query: str,
    params: dict[str, Any],
) -> int:
    try:
        result = await session.execute(text(query), params)
        value = result.scalar_one()
        await session.commit()
        return value
    except DBAPIError as exc:
        await session.rollback()

        sqlstate = (
            getattr(exc.orig, "sqlstate", None)
            or getattr(exc.orig, "pgcode", None)
        )
        if sqlstate == "P0001":
            raise HTTPException(status_code=409, detail=str(exc.orig)) from exc
        if sqlstate == "23503":
            raise HTTPException(
                status_code=404,
                detail=f"Связанная запись не найдена: {exc.orig}",
            ) from exc
        if sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail=f"Конфликт уникальности: {exc.orig}",
            ) from exc
        raise


async def _get_remittance(
    remittance_id: int,
    session: AsyncSession,
) -> dict[str, Any]:
    result = await session.execute(
        text("""
            SELECT remittance_id,
                   accrual_id,
                   remitted_at,
                   amount,
                   reference_number
            FROM remittance
            WHERE remittance_id = :remittance_id
        """),
        {"remittance_id": remittance_id},
    )
    remittance = result.mappings().first()
    if remittance is None:
        raise HTTPException(status_code=404, detail="Перечисление не найдено")
    return dict(remittance)


async def _get_accrual(
    accrual_id: int,
    session: AsyncSession,
) -> dict[str, Any]:

    result = await session.execute(
        text("""
            SELECT accrual_id,
                   establishment_id,
                   establishment_name,
                   period_start,
                   period_end,
                   accrued_at,
                   revenue_amount,
                   accrual_amount,
                   remittance_count,
                   remitted_amount,
                   outstanding_amount
            FROM v_accrual_remittances
            WHERE accrual_id = :accrual_id
        """),
        {"accrual_id": accrual_id},
    )
    accrual = result.mappings().first()
    if accrual is None:
        raise HTTPException(status_code=404, detail="Начисление не найдено")
    return dict(accrual)


async def _get_refund_detail(
    refund_id: int,
    session: AsyncSession,
) -> dict[str, Any]:
    refund_result = await session.execute(
        text("""
            SELECT refund_id,
                   service_receipt_id,
                   requested_at,
                   amount,
                   status,
                   processed_at,
                   reason,
                   reference_number
            FROM service_refund
            WHERE refund_id = :refund_id
        """),
        {"refund_id": refund_id},
    )
    refund = refund_result.mappings().first()
    if refund is None:
        raise HTTPException(status_code=404, detail="Возврат не найден")

    receipt_result = await session.execute(
        text("""
            SELECT service_receipt_id,
                   establishment_id,
                   visit_session_id,
                   issued_at,
                   payment_status,
                   paid_at,
                   total_amount
            FROM service_receipt
            WHERE service_receipt_id = :service_receipt_id
        """),
        {"service_receipt_id": refund["service_receipt_id"]},
    )
    receipt = receipt_result.mappings().first()
    if receipt is None:
        raise HTTPException(status_code=404, detail="Сервисный чек не найден")

    items_result = await session.execute(
        text("""
            SELECT line_number,
                   catalog_item_id,
                   item_name,
                   item_type,
                   quantity,
                   unit_price,
                   line_total
            FROM v_service_receipt_details
            WHERE service_receipt_id = :service_receipt_id
              AND line_number IS NOT NULL
            ORDER BY line_number
        """),
        {"service_receipt_id": refund["service_receipt_id"]},
    )

    return {
        **dict(refund),
        "receipt": {
            **dict(receipt),
            "items": [dict(row) for row in items_result.mappings().all()],
        },
    }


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
            raise HTTPException(status_code=409, detail=str(exc.orig)) from exc
        if sqlstate == "23503":
            raise HTTPException(
                status_code=404,
                detail=f"Связанная запись не найдена {str(exc.orig)}",
            ) from exc
        if sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail=f"Конфликт уникальности, {str(exc.orig)}",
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


async def _get_receipt(
    receipt_id: int,
    session: AsyncSession,
) -> dict[str, Any]:
    result = await session.execute(
        text("""
            SELECT zoo_receipt_id,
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
            WHERE zoo_receipt_id = :receipt_id
        """),
        {"receipt_id": receipt_id},
    )
    receipt = result.mappings().first()
    if receipt is None:
        raise HTTPException(status_code=404, detail="Чек посещения не найден")
    return dict(receipt)


async def _execute_and_commit_zoo_receipt(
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
                detail=str(exc.orig),
            ) from exc
        if sqlstate == "23505":
            orig = exc.orig
            diag = getattr(orig, "diag", None)
            constraint = (
                getattr(diag, "constraint_name", None)
                or getattr(orig, "constraint_name", None)
            )
            raise HTTPException(
                status_code=409,
                detail=f"Для этого посещения чек уже создан или такая скидка уже добавлена. {diag}, {orig}",
            ) from exc
        raise