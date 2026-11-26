from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.animals import *
from typing import List

router = APIRouter(tags=['Записи кормления животных'])


@router.get('/{animal_id}/feeding_records', status_code=200, response_model=List[FeedingRecordResponse])
async def show_animal_feeding_records(animal_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_feeding_history WHERE animal_id = :animal_id ORDER BY feeding_time DESC")
    result = await session.execute(query, {"animal_id": animal_id})
    feeding_records = result.mappings().all()
    return feeding_records


@router.get('/{animal_id}/feeding_records/latest', status_code=200, response_model=FeedingRecordResponse)
async def show_latest_animal_feeding_record(animal_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_feeding_history WHERE animal_id = :animal_id ORDER BY feeding_time DESC LIMIT 1")
    result = await session.execute(query, {"animal_id": animal_id})
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Животное или депортировано, или не Записей кормления")
    feeding_record = result.mappings().first()
    return feeding_record


@router.get('/{animal_id}/feeding_records/{record_id}', status_code=200, response_model=FeedingRecordResponse)
async def show_animal_feeding_record(animal_id: int, record_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_feeding_history WHERE animal_id = :animal_id AND feeding_record_id = :record_id")
    result = await session.execute(query, {"animal_id": animal_id, "record_id": record_id})
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Животное или депортировано, или не Записей кормления")
    feeding_record = result.mappings().first()
    return feeding_record


@router.post('/{animal_id}/feeding_records', status_code=201, response_model=FeedingRecordResponse)
async def create_animal_feeding_record(animal_id: int, feeding_record: FeedingRecordCreate, session: AsyncSession = Depends(get_session)):
    query = text("""INSERT INTO feeding_record (animal_id, employee_id, feeding_time, food_description, quantity_kg) 
                    VALUES (:animal_id, :employee_id, COALESCE(:feeding_time, CURRENT_TIMESTAMP), :food_description, :quantity_kg) RETURNING feeding_record_id""")
    result = await session.execute(query, {"animal_id": animal_id,
                                           "employee_id": feeding_record.employee_id,
                                           "feeding_time": feeding_record.feeding_time,
                                           "food_description": feeding_record.food_description,
                                           "quantity_kg": feeding_record.quantity_kg})
    await session.commit()
    return await show_animal_feeding_record(animal_id, result.mappings().first()['feeding_record_id'], session)