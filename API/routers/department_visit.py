from fastapi import APIRouter, HTTPException, Depends
from Database.db_conn import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, func, select
from typing import List
from API.schemas.department_visit import *
from .depends import (
    validation_check_exist,
    )
from .transform_ids import transform_party_id_to_session_id

router = APIRouter(tags=["Посещения"])


@router.get('/movements', status_code=200, response_model=List[DepartmentVisitResponse])
async def all_movements_department(session: AsyncSession = Depends(get_session)):
    '''Показывает все движения по отделам, сортируя от последних'''
    query = text('''SELECT * FROM department_visit ORDER BY entered_at DESC''')

    res = await session.execute(query)

    return res.mappings().all()


@router.get('/movements/active_by_party_id/{party_id}', status_code=200, response_model=List[DepartmentVisitResponse])
async def movement_by_party_id(party_id, session: AsyncSession = Depends(get_session), 
    session_id: int = Depends(transform_party_id_to_session_id)):
        query = text('''
        SELECT *
        FROM department_visit
        WHERE session_id = :sid
        ORDER BY entered_at DESC;
    
        ''')
        res = await session.execute(query, {'sid': session_id})

        return res.mappings().all()

@router.get('/movements/by_session_id/{session_id}', status_code=200, response_model=List[DepartmentVisitResponse])
async def movement_by_session_id(session_id: int, session: AsyncSession = Depends(get_session)):
     query = text('''
        SELECT *
        FROM department_visit
        WHERE session_id = :sid
        ORDER BY entered_at DESC;
        ''')
     res = await session.execute(query, {'sid': session_id})

     return res.mappings().all()

@router.get('/movements/active/{session_id}', status_code=200, response_model=DepartmentVisitResponse)
async def check_last_position_active_session_by_party_id(party_id: str, session: AsyncSession = Depends(get_session),
    session_visits: List[DepartmentVisitResponse] = Depends(movement_by_party_id)):
        return session_visits[0]

@router.post('/movements', status_code=201, response_model=DepartmentVisitResponse)
async def register_new_entered(create_visit: DepartmentVisitCreate, session: AsyncSession = Depends(get_session)):
    query = text('''
    INSERT INTO department_visit(session_id, department_id)
VALUES (
    :session_id, :department_id)
    RETURNING *;
    ''')

    ans = await session.execute(query, create_visit.model_dump())
    await session.commit()
    return ans.mappings().first()


@router.patch('/movements/{movement_id}/close', status_code=200, response_model=DepartmentVisitResponse)
async def close_department_visit(movement_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''UPDATE department_visit 
    SET exited_at = CURRENT_TIMESTAMP
    WHERE department_visit_id = :movement_id 
    RETURNING *;''')

    ans = await session.execute(query, {'movement_id': movement_id})
    await session.commit()
    return ans.mappings().first()