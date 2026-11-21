from datetime import date
from pydantic import BaseModel, Field, AfterValidator
from typing import Annotated, Optional
from datetime import datetime

class VisitSessionCreate(BaseModel):
    '''Data for create a visit_session'''
    party_id: str = Field(min_length=11, max_length=11, pattern=r'(ГП | ЛП)-\d\d\d\d\d\d\d\d')


class VisitSessionGet(BaseModel):
    '''Поиск по обычному party_id'''
    party_id: str = Field(min_length=11, max_length=11, pattern=r'(ГП | ЛП)-\d\d\d\d\d\d\d\d')

class VisitSessionResponse(BaseModel):
    '''То, что будет в ответе - айди сессии, айди посетителя, и конец с duration_minutes'''
    session_id: int
    party_id: str
    started_at: datetime
    ended_at: datetime | None
    duration_minutes: int | None