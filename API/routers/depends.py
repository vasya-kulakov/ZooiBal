from email.policy import HTTP
from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.groups import *
from sqlalchemy.exc import IntegrityError

'''EMPLOYEE'''

async def check_now_specialization(employee_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''SELECT specialization FROM v_employee_specialization WHERE employee_id = :employee_id''')
    ans = await session.execute(query, {'employee_id': employee_id})
    return ans.scalar_one()


async def check_enum_specialization(specialization):
    table_name = (
        specialization.value
        if hasattr(specialization, "value")
        else str(specialization)
    )

    allowed_tables = {"housekeeping_employee",
    "accountant_employee",
    "programmer_employee",
    'keeper_employee',
    "analyst_employee",
    'veterinarian_employee',
    "controller_employee",
    "administration_employee"}

    if table_name not in allowed_tables:
        raise HTTPException(status_code=422, detail='Несоответствие enum типа specialization')



'''VISIT_SESSION'''
async def validation_check_exist_session(
    party_id, session: AsyncSession = Depends(get_session)):
    '''Проверка существования сессии'''
    query = text('SELECT 1 FROM visit_session WHERE party_id = :pid')
    ans = await session.execute(query, {'pid': party_id})
    if ans.first() is None:
        raise HTTPException(status_code=404, detail='party_id не зарегестрирован, как сессия')



async def validation_check_exist(party_id, session: AsyncSession = Depends(get_session)):
    '''Существует ли данный party_id'''
    query = text('''
    SELECT EXISTS(SELECT 1 FROM visitor WHERE party_id = :pid) 
    OR EXISTS(SELECT 1 FROM visit_group WHERE party_id = :pid)
    ''')

    res = await session.execute(query, {'pid': party_id})
    if not res.scalars():
        raise HTTPException(status_code=404, detail='Данной сессии не существует')

'''GROUPS AND VISITORS'''
async def validation_check_exist_party_id(
    member: GroupMemberCreateCheckDelete,
    session: AsyncSession = Depends(get_session),
):
    '''Проверяет, существует ли посетитель с указанным party_id'''
    query = text('SELECT 1 FROM visitor WHERE party_id = :visitor_party_id')
    res = await session.execute(query, member.model_dump())
    if res.first() is None:
        raise HTTPException(
            status_code=404,
            detail='Посетителя не существует',
        )

async def validation_check_not_start_group(
    party_id: str,
    session: AsyncSession = Depends(get_session),
):
    '''Существование сеанса'''
    query = text('SELECT 1 FROM visit_session WHERE party_id = :party_id')
    res = await session.execute(query, {'party_id': party_id})
    if res.first() is not None:
        raise HTTPException(
            status_code=409,
            detail='Нельзя изменять группу с существующим сеансом',
        )


async def validation_check_exist_member_in_group(
    member: GroupMemberCreateCheckDelete,
    session: AsyncSession = Depends(get_session),
):
    '''Проверка существования участника в группе, которого хотят добавить в другую'''
    query = text('''
        SELECT gm.group_party_id
        FROM group_member gm
        WHERE gm.visitor_party_id = :visitor_party_id 
        AND EXISTS 
        (SELECT 1 FROM visit_session vs WHERE vs.party_id = gm.group_party_id AND vs.ended_at IS NULL)
    ''')
    res = await session.execute(query, member.model_dump())
    if res.first() is not None:
        raise HTTPException(
            status_code=409,
            detail='Посетитель существует уже в другой группе, которая уже начала сессию, но не завершила ее',
        )


async def to_delete_member_in_group(party_id: str, member: GroupMemberCreateCheckDelete, session: AsyncSession = Depends(get_session)):
    '''Проверка существования посетителя в группе перед удалением'''
    query = text('''
        SELECT group_party_id
        FROM group_member
        WHERE visitor_party_id = :vpid AND group_party_id = :gpid
    ''')

    res = await session.execute(query, {'vpid': member.visitor_party_id, 'gpid': party_id})

    if res.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail='Посетителя нет в этой группе')


async def exist_group(party_id: str, session: AsyncSession = Depends(get_session)):
    '''Cуществует ли группа или нет'''
    query = text('SELECT EXISTS (SELECT 1 FROM visit_group WHERE party_id = :party_id)')

    res = await session.execute(query, {'party_id': party_id})
    e_group = bool(res.scalar())
    if not e_group:
        raise HTTPException(status_code=404, detail=f'party_id {party_id} не существует')

async def block_group_to_change(
    party_id: str, 
    session: AsyncSession = Depends(get_session)
) -> None:
    lock_query = text('''
        SELECT 1
        FROM visit_group vg
        WHERE vg.party_id = :party_id
        FOR UPDATE OF vg
    ''')
    await session.execute(lock_query, {'party_id': party_id})