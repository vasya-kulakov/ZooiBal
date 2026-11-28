from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.groups import *
from sqlalchemy.exc import IntegrityError
from .depends import (validation_check_not_start_group, 
                      validation_check_exist_party_id, 
                      validation_check_exist_member_in_group,
                      to_delete_member_in_group,
                      block_group_to_change,
                      exist_group)
router = APIRouter(tags=["Группы"])


@router.get('/groups', response_model=List[VisitGroupResponse], status_code=200)
async def get_group(session: AsyncSession = Depends(get_session)):
    ans = await session.execute(text(
        '''
        SELECT *
        FROM visit_group
        '''))

    return ans.mappings().all()


@router.get('/groups/{party_id}', response_model=VisitGroupResponse, status_code=200)
async def get_group_by_name(party_id: str, session: AsyncSession = Depends(get_session)):
    group = await session.execute(text(
        '''
        SELECT *
        FROM visit_group
        WHERE party_id = :party_id;
        '''
        
        ), {'party_id': party_id})

    group = group.mappings().first()

    if group is None:
        raise HTTPException(status_code=404, detail=f'Группы с {party_id} не существует')

    return group

@router.post('/groups', response_model=VisitGroupResponse, status_code=201)
async def create_group(group: VisitGroupCreate, session: AsyncSession = Depends(get_session)):
    query = text(
        '''
        INSERT INTO visit_group
        VALUES
            (:party_id, :group_name)
        RETURNING *;
        ''')

    try:
        ans = await session.execute(query, group.model_dump())
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail=f'Группа с id {group.model_dump()['party_id']} уже существует')

    return ans.mappings().first()


@router.patch('/groups/{party_id}', response_model=VisitGroupResponse, status_code=200)
async def change_group_name(party_id: str, name: VisitGroupUpdate, session: AsyncSession = Depends(get_session)):
    update_data = name.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=422,
            detail="Необходимо указать name для обновления"
        )

    allowed_fields = {"group_name"}

    if not set(update_data).issubset(allowed_fields):
        raise HTTPException(
            status_code=422,
            detail="Переданы недопустимые поля"
        )

    set_clause = ", ".join(
        f"{field} = :{field}" for field in update_data
    )

    update_data["party_id"] = party_id

    query = text(f"""
        UPDATE visit_group
        SET {set_clause}
        WHERE party_id = :party_id
        RETURNING party_id, group_name;
    """)

    try:
        result = await session.execute(query, update_data)
        updated_group = result.mappings().first()

        if updated_group is None:
            await session.rollback()
            raise HTTPException(
                status_code=404,
                detail="Группа не найдена"
            )

        await session.commit()

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Конфликт уникальности или ограничений БД"
        )

    return updated_group


@router.get('/groups/{party_id}/members', status_code=200, response_model=List[GroupMemberResponse],
            dependencies=[Depends(exist_group)])
async def get_members_group(party_id: str, session: AsyncSession = Depends(get_session)):
    query = text(
        '''
        SELECT gm.visitor_party_id, v.name AS visitor_name
        FROM group_member gm
        INNER JOIN visitor v ON gm.visitor_party_id = v.party_id
        WHERE gm.group_party_id = :party_id
        '''
    )

    result = await session.execute(query, {'party_id': party_id})
    members = result.mappings().all()

    if not members:
        raise HTTPException(
            status_code=404,
            detail=f'Группа с ID {party_id} не найдена или в ней нет участников'
        )

    return members


@router.post(
    '/groups/{party_id}/members',
    status_code=201,
    response_model=List[GroupMemberResponse],
    dependencies=[
        Depends(block_group_to_change),
        Depends(validation_check_not_start_group),
        Depends(validation_check_exist_party_id),
        Depends(validation_check_exist_member_in_group)
    ],
)
async def add_member_group(
    party_id: str, 
    member: GroupMemberCreateCheckDelete,
    session: AsyncSession = Depends(get_session),
):

    insert_query = text('''
        INSERT INTO group_member (group_party_id, visitor_party_id)
        VALUES (:party_id, :visitor_party_id)
    ''')

    select_query = text('''
        SELECT gm.visitor_party_id, v.name AS visitor_name
        FROM group_member gm
        INNER JOIN visitor v ON gm.visitor_party_id = v.party_id
        WHERE gm.group_party_id = :party_id
    ''')

    params = {'party_id': party_id} | member.model_dump()

    try:
        await session.execute(insert_query, params)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail='Участник уже состоит в группе или передан неверный ID',
        )

    res = await session.execute(select_query, {'party_id': party_id})
    return res.mappings().all()



@router.delete(
    '/groups/{party_id}/members/{visitor_party_id}',
    status_code=204,
    dependencies=[
    Depends(block_group_to_change),
    Depends(validation_check_exist_party_id),
    Depends(validation_check_not_start_group),
    Depends(to_delete_member_in_group)
    ]
    
    )
async def delete_member_in_group(
    party_id: str, visitor_party_id: str, session:AsyncSession = Depends(get_session)) -> None:
    query = text(
        '''
        DELETE FROM group_member WHERE group_party_id = :party_id AND visitor_party_id = :visitor_party_id;
        '''
        )
    params = {
    'party_id': party_id,
    'visitor_party_id': visitor_party_id
}

    try:
        q = await session.execute(query, params)
        await session.commit()
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f'Get error like {str(e)}')

    return 