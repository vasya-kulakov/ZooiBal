from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.building import *
from API.schemas.department import DepartmentResponse
from typing import List
router = APIRouter(tags=['Здания'], prefix='/building')


@router.get('/', status_code=200, response_model=List[BuildingDepartmentResponse])
async def show_buildings(session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM building")
    result = await session.execute(query)
    buildings = result.mappings().all()
    return buildings

@router.get('/{building_id}', status_code=200, response_model=BuildingDepartmentResponse)
async def show_building(building_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM building WHERE building_id = :building_id")
    result = await session.execute(query, {"building_id": building_id})
    building = result.mappings().first()
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return building

@router.post('/', status_code=201, response_model=BuildingDepartmentResponse)
async def create_building(building: BuildingCreate, session: AsyncSession = Depends(get_session)):
    query = text("INSERT INTO building (name, address, description) VALUES (:name, :address, :description) RETURNING *")
    result = await session.execute(query, {"name": building.name, "address": building.address, "description": building.description})
    await session.commit()
    return result.mappings().first()

@router.patch('/{building_id}', status_code=200, response_model=BuildingDepartmentResponse)
async def update_building(building_id: int, building: BuildingCreate, session: AsyncSession = Depends(get_session)):
    query = text("""UPDATE building SET 
    name = :name,
   address = :address, 
   description = :description WHERE building_id = :building_id RETURNING *""")
    result = await session.execute(query, {"name": building.name, "address": building.address, "description": building.description, "building_id": building_id})
    await session.commit()
    return result.mappings().first()



@router.get('/{building_id}/departments', status_code=200, response_model=List[DepartmentResponse])
async def show_building_departments(building_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM department WHERE building_id = :building_id")
    result = await session.execute(query, {"building_id": building_id})
    departments = result.mappings().all()
    return departments