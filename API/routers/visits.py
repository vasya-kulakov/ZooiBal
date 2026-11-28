from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from API.schemas.visits import VisitSessionCreate, VisitSessionResponse, VisitSessionGet
from Database.db_conn import get_session
from .depends import (
    block_group_to_change,
    validation_check_exist as vce,
    validation_check_exist_session as vces,
)


router = APIRouter(tags=["Сессии визита"])


@router.get('/visits', status_code=201, response_model=List[VisitSessionResponse])
async def all_visits(session: AsyncSession = Depends(get_session)):
    ans = await session.execute(text(
        '''SELECT *
        FROM visit_session
        ORDER BY started_at DESC'''))

    return ans.mappings().all()




@router.get('/visits/{party_id}', status_code=200, response_model=VisitSessionResponse, 
            dependencies=[Depends(vces)])
async def visit_by_party_id(party_id, session: AsyncSession = Depends(get_session)):
    '''Просмотр сессии по id'''
    ans = await session.execute(text('''
    SELECT * FROM visit_session WHERE party_id = :pid
    
    '''), {'pid': party_id})

    return ans.mappings().first()



@router.post('/visits', status_code=201, response_model=VisitSessionResponse,
            dependencies=[Depends(vce), Depends(block_group_to_change)])
async def visit_create_id(party_id, session: AsyncSession = Depends(get_session)):
    '''Создание сессии'''
    query = text(
        '''
        INSERT INTO visit_session(party_id)
            VALUES
            (:party_id)
        RETURNING *;
        ''')

    ans = await session.execute(query, {'party_id': party_id})
    await session.commit()
    return ans.mappings().first()


@router.get('/visits/active/{party_id}', status_code=200, response_model=VisitSessionResponse,
             dependencies=[Depends(vces)])
async def active_session_id(
    party_id: str, session: AsyncSession = Depends(get_session)
):
    """Нахождение ID активной сессии посетителя или группы"""
    query = text("""
        SELECT *
        FROM visit_session 
        WHERE party_id = :pid AND ended_at IS NULL
        LIMIT 1
    """)
    result = await session.execute(query, params={"pid": party_id})
    active_visit_session = result.mappings().first()

    if active_visit_session is None:
        raise HTTPException(
            status_code=404, detail=f"У {party_id} нет активной сессии или она закрыта"
        )

    return active_visit_session

@router.patch('/visits/{party_id}/close', status_code=201, response_model=VisitSessionResponse,
             dependencies=[Depends(vces), Depends(active_session_id)])
async def close_session(party_id: str, session: AsyncSession = Depends(get_session)):
    query = text(
        '''
        UPDATE visit_session
        SET ended_at = CURRENT_TIMESTAMP
        WHERE party_id = :pid AND ended_at IS NULL
        RETURNING *;
        ''')

    ans = await session.execute(query, {'pid': party_id})
    await session.commit()
    return ans.mappings().first()

