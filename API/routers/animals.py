from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.animals import *
from typing import List
from .animals_medical_record import router as animals_medical_record_router
from .animals_feeding_record import router as animals_feeding_record_router

router = APIRouter(tags=['Животные и информация о них'], prefix='/animals')
router.include_router(animals_medical_record_router)
router.include_router(animals_feeding_record_router)


@router.get('/', status_code=200, response_model=List[AnimalResponse])
async def show_animals(session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM animal")
    result = await session.execute(query)
    animals = result.mappings().all()
    return animals

@router.get('/{animal_id}', status_code=200, response_model=AnimalResponse)
async def show_animal_by_id(animal_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM animal WHERE animal_id = :animal_id")
    result = await session.execute(query, {"animal_id": animal_id})
    animal = result.mappings().first()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    return animal

@router.post('/', status_code=201, response_model=AnimalResponse)
async def create_animal(animal: AnimalCreate, session: AsyncSession = Depends(get_session)):
    query = text("""INSERT INTO animal (species_id, department_id, name, sex, birth_date, arrival_date) 
                    VALUES (:species_id, :department_id, :name, :sex, :birth_date, :arrival_date) RETURNING *""")
    result = await session.execute(query, {"species_id": animal.species_id,
                                           "department_id": animal.department_id,
                                           "name": animal.name,
                                           "sex": animal.sex,
                                           "birth_date": animal.birth_date,
                                           "arrival_date": animal.arrival_date})
    await session.commit()
    return result.mappings().first()

@router.patch('/{animal_id}', status_code=200, response_model=AnimalResponse)
async def update_animal(animal_id: int, animal: AnimalUpdate, session: AsyncSession = Depends(get_session)):
    query = text("""UPDATE animal 
    SET species_id = :species_id, 
    department_id = :department_id, 
    name = :name, sex = :sex, 
    birth_date = :birth_date, 
    arrival_date = :arrival_date 
    WHERE animal_id = :animal_id 
    RETURNING *""")
    result = await session.execute(query, {"species_id": animal.species_id,
                                           "department_id": animal.department_id,
                                           "name": animal.name,
                                           "sex": animal.sex,
                                           "birth_date": animal.birth_date,
                                           "arrival_date": animal.arrival_date,
                                           "animal_id": animal_id})
    await session.commit()
    return result.mappings().first()

@router.patch('/{animal_id}/departure', status_code=200, response_model=AnimalResponse)
async def mark_animal_departure(animal_id: int, departure: AnimalDeparture, session: AsyncSession = Depends(get_session)):
    query = text("""UPDATE animal 
    SET departure_date = COALESCE(:departure_date, CURRENT_TIMESTAMP) 
    WHERE animal_id = :animal_id 
    RETURNING *""")
    result = await session.execute(query, {"departure_date": departure.departure_date,
                                           "animal_id": animal_id})
    await session.commit()
    return result.mappings().first()


@router.get('/species', status_code=200, response_model=List[SpeciesResponse])
async def show_species(session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM species")
    result = await session.execute(query)
    species = result.mappings().all()
    return species

