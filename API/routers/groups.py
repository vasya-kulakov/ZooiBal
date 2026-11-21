from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.shemas.groups import *
from sqlalchemy.exc import IntegrityError
from .depends import validation_check_not_start_group, validation_check_exist_party_id, validation_check_exist_member_in_group
router = APIRouter()


async def validation_check_not_start_group(
    party_id: str,
    session: AsyncSession = Depends(get_session),
):
    query = text('SELECT 1 FROM visit_session WHERE party_id = :party_id')
    res = await session.execute(query, {'party_id': party_id})
    if res.first() is not None:
        raise HTTPException(
            status_code=409,
            detail='Нельзя изменять группу с существующим сеансом',
        )


async def validation_check_exist_party_id(
    member: GroupMemberCreate,
    session: AsyncSession = Depends(get_session),
):
    query = text('SELECT 1 FROM visitor WHERE party_id = :visitor_party_id')
    res = await session.execute(query, member.model_dump())
    if res.first() is None:
        raise HTTPException(
            status_code=404,
            detail='Посетителя не существует',
        )


async def validation_check_exist_member_in_group(
    member: GroupMemberCreate,
    session: AsyncSession = Depends(get_session),
):
    # Проверьте имя столбца: group_party_id или group_party
    query = text('''
        SELECT group_party_id
        FROM group_member
        WHERE visitor_party_id = :visitor_party_id
    ''')
    res = await session.execute(query, member.model_dump())
    if res.first() is not None:
        raise HTTPException(
            status_code=409,
            detail='Посетитель существует уже в другой группе',
        )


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
        await session.roolback()
        raise HTTPException(status_code=422, detail=f'Группа с id {group.model_dump()['party_id']} уже существует')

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


@router.get('/groups/{party_id}/members', status_code=200, response_model=List[GroupMemberResponse])
async def get_members_group(party_id: str, session: AsyncSession = Depends(get_session)):
    query = text(
        '''
        SELECT gm.visitor_party_id, v.name as visitor_name
        FROM group_member gm 
        INNER JOIN visitor v ON gm.visitor_party_id = v.party_id
        WHERE gm.group_party_id = :party_id
        ''')

    group_member = await session.execute(query, {'party_id': party_id})
    if group_member is None:
        raise HTTPException(status_code=404, detail=f'Группы с {party_id} не существует')

    return group_member.mappings().all()


@router.post(
    '/groups/{party_id}/members',
    status_code=201,
    response_model=List[GroupMemberResponse],
    dependencies=[
        Depends(validation_check_not_start_group),
        Depends(validation_check_exist_party_id),
        Depends(validation_check_exist_member_in_group),
    ],
)
async def add_member_group(
    party_id: str, 
    member: GroupMemberCreate,
    session: AsyncSession = Depends(get_session),
):
    lock_query = text('''
        SELECT 1
        FROM group_member
        WHERE group_party_id = :party_id
        FOR UPDATE
    ''')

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
        await session.execute(lock_query, {'party_id': party_id})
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
    '/groups/{party_id}/{visitor_party_id}',
    status_code=204,
    dependencies=[
    Depends(validation_check_exist_party_id),
    Depends(validation_check_not_start_group)
    ]
    
    )
async def delete_member_in_group(party_id: str, member: GroupMemberCreate, session:AsyncSession = Depends(get_session)):
    query = text(
        '''
        DELETE FROM group_member WHERE group_party_id = :party_id AND visitor_party_id = :visitor_party_id;
        '''
        )
    params = {'party_id': party_id} | member.model_dump()
    try:
        q = await session.execute(query, params)
        await session.commit()
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f'Get error like {str(e)}')


    return {'msg': 'Delete was Sucessfull'}