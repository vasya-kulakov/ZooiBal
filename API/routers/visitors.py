from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.visitors import *

router = APIRouter(tags=["Посетители"])

@router.get("/visitors", response_model=List[VisitorResponse], status_code=200)
async def get_visitors(
    session: AsyncSession = Depends(get_session)
):
    result = await session.execute(
        text("""
            SELECT
                party_id,
                name,
                birth_date,
                phone,
                email
            FROM visitor
            ORDER BY party_id;
        """)
    )

    return result.mappings().all()

@router.get('/visitors/{party_id}', response_model=VisitorResponse, status_code=200)
async def visitor_id(party_id: str, session: AsyncSession = Depends(get_session)):
    ans = await session.execute(text(
        '''
        SELECT party_id,
                name,
                birth_date,
                phone,
                email
        FROM visitor 
        WHERE party_id = :id
        '''
        ), {'id': party_id})

    visitor = ans.mappings().first()
    if visitor is None:
        raise HTTPException(
            status_code=404,
            detail="Посетитель не найден"
    )
    return visitor

@router.post('/visitors', response_model=VisitorResponse, status_code=201)
async def add_visitor(
    visitor: VisitorCreate,  
    session: AsyncSession = Depends(get_session)
):
    query = text('''
        INSERT INTO visitor (party_id, name, birth_date, phone, email)
        VALUES (:party_id, :name, :birth_date, :phone, :email)
        RETURNING party_id, name, birth_date, phone, email;
    ''')
    
    try:
        result = await session.execute(query, visitor.model_dump())
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Посетитель с таким ID или телефоном уже существует"
        )

    return result.mappings().first()



@router.patch(
    "/visitors/{party_id}",
    response_model=VisitorResponse,
    status_code=200
)
async def update_visitor(
    party_id: str,
    visitor: VisitorUpdate,
    session: AsyncSession = Depends(get_session)
):
    update_data = visitor.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=422,
            detail="Необходимо указать хотя бы одно поле для обновления"
        )

    allowed_fields = {"name", "birth_date", "phone", "email"}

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
        UPDATE visitor
        SET {set_clause}
        WHERE party_id = :party_id
        RETURNING party_id, name, birth_date, phone, email;
    """)

    try:
        result = await session.execute(query, update_data)
        updated_visitor = result.mappings().first()

        if updated_visitor is None:
            await session.rollback()
            raise HTTPException(
                status_code=404,
                detail="Посетитель не найден"
            )

        await session.commit()

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Конфликт уникальности или ограничений БД"
        )

    return updated_visitor
