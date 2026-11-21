
from datetime import date
from pydantic import BaseModel, Field, AfterValidator
from typing import Annotated

class VisitorCreate(BaseModel):
    """Данные для создания профиля посетителя."""

    party_id: str = Field(pattern=r'ЛП-\d\d\d\d\d\d\d\d')
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    phone: str = Field(min_length=1, max_length=50)
    email: str | None = Field(default=None, max_length=100)


class VisitorUpdate(BaseModel):
    """Данные для изменения профиля посетителя."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    birth_date: date | None = None
    phone: str | None = Field(default=None, min_length=1, max_length=50)
    email: str | None = Field(default=None, max_length=100)


class VisitorResponse(BaseModel):
    """Данные посетителя в ответе API."""

    party_id: str = Field(pattern=r'ЛП-\d\d\d\d\d\d\d\d')
    name: str
    birth_date: date
    phone: str
    email: str | None
