from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession
from .depends_to_payment import _execute_and_commit as _call_function_and_commit, _get_accrual, _get_remittance, _execute_scalar_and_commit
from API.schemas.finances import (
    AccrualCreate,
    AccrualResponse,
    RemittanceCreate,
    RemittanceResponse,
)
from Database.db_conn import get_session


router = APIRouter(tags=["Финансы"])





@router.get("/accruals", response_model=list[AccrualResponse])
async def get_accruals(
    establishment_id: int | None = None,
    period_from: date | None = None,
    period_to: date | None = None,
    session: AsyncSession = Depends(get_session),
):
    if (
        period_from is not None
        and period_to is not None
        and period_from > period_to
    ):
        raise HTTPException(
            status_code=422,
            detail="period_from не может быть позже period_to",
        )

    filters = []
    params: dict[str, Any] = {}

    if establishment_id is not None:
        filters.append("establishment_id = :establishment_id")
        params["establishment_id"] = establishment_id

    if period_from is not None:
        filters.append("period_end >= :period_from")
        params["period_from"] = period_from

    if period_to is not None:
        filters.append("period_start <= :period_to")
        params["period_to"] = period_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    result = await session.execute(
        text(f"""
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
            {where_clause}
            ORDER BY period_start DESC, accrual_id DESC
        """),
        params,
    )
    return [dict(row) for row in result.mappings().all()]


@router.get(
    "/accruals/{accrual_id}",
    response_model=AccrualResponse,
)
async def get_accrual(
    accrual_id: int,
    session: AsyncSession = Depends(get_session),
):
    return await _get_accrual(accrual_id, session)


@router.post(
    "/accruals",
    status_code=201,
    response_model=AccrualResponse,
)
async def create_accrual(
    accrual: AccrualCreate,
    session: AsyncSession = Depends(get_session),
):
    accrual_id = await _execute_scalar_and_commit(
        session,
        """
            SELECT public.create_accrual(
                :p_establishment_id,
                :p_period_start,
                :p_period_end
            )
        """,
        {
            "p_establishment_id": accrual.establishment_id,
            "p_period_start": accrual.period_start,
            "p_period_end": accrual.period_end,
        },
    )
    return await _get_accrual(accrual_id, session)


@router.get(
    "/remittances",
    response_model=list[RemittanceResponse],
)
async def get_remittances(
    accrual_id: int | None = None,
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

    if accrual_id is not None:
        filters.append("accrual_id = :accrual_id")
        params["accrual_id"] = accrual_id

    if date_from is not None:
        filters.append("remitted_at::date >= :date_from")
        params["date_from"] = date_from

    if date_to is not None:
        filters.append("remitted_at::date <= :date_to")
        params["date_to"] = date_to

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    result = await session.execute(
        text(f"""
            SELECT remittance_id,
                   accrual_id,
                   remitted_at,
                   amount,
                   reference_number
            FROM remittance
            {where_clause}
            ORDER BY remitted_at DESC, remittance_id DESC
        """),
        params,
    )
    return [dict(row) for row in result.mappings().all()]


@router.get(
    "/remittances/{remittance_id}",
    response_model=RemittanceResponse,
)
async def get_remittance(
    remittance_id: int,
    session: AsyncSession = Depends(get_session),
):
    return await _get_remittance(remittance_id, session)


@router.post(
    "/remittances",
    status_code=201,
    response_model=RemittanceResponse,
)
async def create_remittance(
    remittance: RemittanceCreate,
    session: AsyncSession = Depends(get_session),
):
    remittance_id = await _execute_scalar_and_commit(
        session,
        """
            SELECT public.create_remittance(
                :p_accrual_id,
                :p_amount,
                :p_reference_number
            )
        """,
        {
            "p_accrual_id": remittance.accrual_id,
            "p_amount": remittance.amount,
            "p_reference_number": remittance.reference_number,
        },
    )
    return await _get_remittance(remittance_id, session)