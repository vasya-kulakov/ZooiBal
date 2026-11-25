from .visits import active_session_id
from sqlalchemy import text
from fastapi import Depends
from API.schemas.visits import VisitSessionResponse
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session


async def transform_party_id_to_session_id(party_id: str, session: AsyncSession = Depends(get_session)):
    row_ans = await active_session_id(party_id, session)
    session_id = row_ans['session_id']
    return session_id