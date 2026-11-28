from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.serviceEstablishment import *
from .serviceestcatalog import router as ser_router

router = APIRouter(tags=['Набор услуг и товаров предприятия'], prefix='/service-establishment')

router.include_router(ser_router)


@router.get('/', status_code=200, response_model=List[ServiceEstablishmentResponse])
async def get_all_service_establishment(session: AsyncSession = Depends(get_session)):
    query = text('''SELECT * FROM service_establishment''')
    ans = await session.execute(query)
    return ans.mappings().all()



@router.get('/{establishment_id}', status_code=200, response_model=ServiceEstablishmentResponse)
async def get_se_by_id(establishment_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''SELECT * FROM service_establishment WHERE establishment_id = :esid''')
    ans = await session.execute(query, {'esid': establishment_id})
    
    service_establishment = ans.mappings().one_or_none()
    if service_establishment is None:
        raise HTTPException(status_code=404, detail=f'Нет корпорации с {establishment_id=}')
    return service_establishment


@router.post('/', status_code=201, response_model=ServiceEstablishmentResponse)
async def add_service_establishment(est: ServiceEstablishmentCreate, session: AsyncSession = Depends(get_session)):
    query = text('''
    INSERT INTO service_establishment(department_id, name, address, phone)
    VALUES (:department_id, :name, :address, :phone) RETURNING establishment_id;
    ''')

    ans = await session.execute(query, est.model_dump())

    await session.commit()

    return await get_se_by_id(ans.mappings().first()['establishment_id'], session)


@router.patch('/{establishment_id}', status_code=200, response_model=ServiceEstablishmentResponse)
async def change_smthg_in_service(establishment_id: int, new_info: ServiceEstablishmentUpdate, session: AsyncSession = Depends(get_session)):
    query = text("""
    UPDATE service_establishment
    SET 
        department_id = COALESCE(:department_id, department_id),
        name = COALESCE(:name, name),
        address = COALESCE(:address, address),
        phone = COALESCE(:phone, phone),
        is_active = COALESCE(:is_active, is_active)
    WHERE establishment_id = :establishment_id
    RETURNING establishment_id, department_id, name, address, phone, is_active
    """)

    ans = await session.execute(query, {'establishment_id': establishment_id, **new_info.model_dump()})
    await session.commit()
    return ans.mappings().first()



