from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.animals import *
from typing import List

router = APIRouter(tags=['Медицинские записи животных'])


@router.get('/{animal_id}/medical_records', status_code=200, response_model=List[MedicalRecordResponse])
async def show_animal_medical_records(animal_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_medical_history WHERE animal_id = :animal_id")
    result = await session.execute(query, {"animal_id": animal_id})
    medical_records = result.mappings().all()
    return medical_records

@router.get('/{animal_id}/medical_records/latest', status_code=200, response_model=MedicalRecordResponse)
async def show_latest_animal_medical_record(animal_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_medical_history WHERE animal_id = :animal_id ORDER BY examination_date DESC LIMIT 1")
    result = await session.execute(query, {"animal_id": animal_id})
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Животное или депортировано, или не имеет медицинских записей")
    medical_record = result.mappings().first()
    return medical_record


@router.get('/{animal_id}/medical_records/{record_id}', status_code=200, response_model=MedicalRecordResponse)
async def show_animal_medical_record(animal_id: int, record_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM v_animal_medical_history WHERE animal_id = :animal_id AND medical_record_id = :record_id")
    result = await session.execute(query, {"animal_id": animal_id, "record_id": record_id})
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Животное или депортировано, или не имеет медицинских записей")
    medical_record = result.mappings().first()
    return medical_record


@router.post('/{animal_id}/medical_records', status_code=201, response_model=MedicalRecordResponse)
async def create_animal_medical_record(animal_id: int, medical_record: MedicalRecordCreate, session: AsyncSession = Depends(get_session)):
    query = text("""INSERT INTO medical_record (veterinarian_id, animal_id, examination_date, diagnosis, treatment, notes) 
                    VALUES (:veterinarian_id, :animal_id, COALESCE(:examination_date, CURRENT_TIMESTAMP), :diagnosis, :treatment, :notes) RETURNING medical_record_id""")
    result = await session.execute(query, {"veterinarian_id": medical_record.veterinarian_id,
                                           "animal_id": animal_id,
                                           "examination_date": medical_record.examination_date,
                                           "diagnosis": medical_record.diagnosis,
                                           "treatment": medical_record.treatment,
                                           "notes": medical_record.notes})
    await session.commit()
    return await show_animal_medical_record(animal_id, result.mappings().first()['medical_record_id'], session)