from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from API.shemas.visits import VisitSessionCreate, VisitSessionResponse, VisitSessionGet
from Database.db_conn import get_session
from .depends import validation_check_exist as vce, validation_check_exist_session as vces
router = APIRouter()


@router.get('/visits', status_code=201, response_model=List[VisitSessionResponse])
async def all_visits(session: AsyncSession = Depends(get_session)):
    ans = await session.execute(text(
        '''SELECT *
        FROM visit_session'''))

    return ans.mappings().all()

@router.get('/visits/{party_id}', status_code=200, response_model=VisitSessionResponse, 
            dependencies=[Depends(vces)])
async def visit_by_party_id(party_id, session: AsyncSession = Depends(get_session)):
    ans = await session.execute(text('''
    SELECT * FROM visit_session WHERE party_id = :pid
    
    '''), {'pid': party_id})

    return ans.mappings().first()

@router.post('/visits', status_code=200, response_model=VisitSessionResponse,
            dependencies=[Depends(vce)])
async def visit_create_id(party_id, session: AsyncSession = Depends(get_session)):
    query = text(
        '''
        INSERT INTO visit_session(party_id)
            VALUES
            (:party_id)
        RETURNING *;
        ''')

    ans = await session.execute(query, {'party_id': party_id})
    session.commit()
    return ans.mappings().first()

    