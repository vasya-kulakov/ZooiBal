from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session

router = APIRouter(tags=['Сотрудники'])

SessionDep = Annotated[AsyncSession, Depends(get_session)]

@router.get('/employes')
async def get_employes(session: SessionDep):
    ans = await session.execute(text('SELECT * FROM employee;'))
    return ans.mappings().all()
