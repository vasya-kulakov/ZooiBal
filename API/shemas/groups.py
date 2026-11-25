
from pydantic import BaseModel, Field


class VisitGroupCreate(BaseModel):
    """Данные для создания группы посетителей."""

    party_id: str = Field(min_length=11, max_length=11, pattern=r'ГП-\d\d\d\d\d\d\d\d')
    group_name: str | None = Field(default=None, max_length=150)


class VisitGroupUpdate(BaseModel):
    """Данные для изменения группы."""

    group_name: str | None = Field(default=None, max_length=150)


class VisitGroupResponse(BaseModel):
    """Данные группы в ответе API."""

    party_id: str
    group_name: str | None


class GroupMemberCreateCheckDelete(BaseModel):
    """Добавление посетителя в группу. Или его удаление, или проверка существования"""

    visitor_party_id: str = Field(min_length=11, max_length=11, pattern=r'ЛП-\d\d\d\d\d\d\d\d')


class GroupMemberResponse(BaseModel):
    """Участник группы в ответе API."""

    visitor_party_id: str
    visitor_name: str
