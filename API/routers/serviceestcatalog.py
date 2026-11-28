from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.serviceEstablishment import *

router = APIRouter()

@router.get('/{establishment_id}/catalog', status_code=200, response_model=List[EstablishmentCatalogResponse])
async def get_catalog(establishment_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''
    SELECT catalog_item_id, item_name, item_type, item_is_active, 
    unit_price, is_available, description, duration_minutes
   
    FROM v_establishment_catalog WHERE establishment_id = :esid
    ''')

    catalog = await session.execute(query, {'esid': establishment_id})

    response = catalog.mappings().all()
    if not response:
        raise HTTPException(status_code=404, detail=f'{establishment_id=} Не найден')

    return response

@router.get('/{establishment_id}/catalog/{catalog_item_id}', status_code=200, response_model=EstablishmentCatalogResponse)
async def get_catalog_by_id(establishment_id: int, catalog_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''
    SELECT catalog_item_id, item_name, item_type, item_is_active, 
    unit_price, is_available, description, duration_minutes
   
    FROM v_establishment_catalog WHERE establishment_id = :esid AND catalog_item_id = :cid;
    ''')

    catalog = await session.execute(query, {'esid': establishment_id, 'cid': catalog_id})

    response = catalog.mappings().first()
    if not response:
        raise HTTPException(status_code=404, detail=f'У {establishment_id=} {catalog_id=} Не найден')
    return response


@router.post('/{establishment_id}/catalog', status_code=201, response_model=EstablishmentCatalogResponse)
async def create_new_position_establishment(create_pos: EstablishmentCatalogCreate, session: AsyncSession = Depends(get_session)):
    query = text('''INSERT INTO establishment_catalog_item(establishment_id, catalog_item_id, unit_price, is_available)
    VALUES (:establishment_id, :catalog_item_id, :unit_price, :is_available) RETURNING establishment_id, catalog_item_id;''')

    response = await session.execute(query, create_pos.model_dump())
    check_query = response.mappings().first()
    
    await session.commit()
    return await get_catalog_by_id(check_query['establishment_id'], check_query['catalog_item_id'], session)


@router.patch(
    '/{establishment_id}/catalog/{catalog_item_id}',
    status_code=200,
    response_model=EstablishmentCatalogResponse,
)
async def update_position(
    establishment_id: int,
    catalog_item_id: int,
    updatecatalog: EstablishmentCatalogUpdate,
    session: AsyncSession = Depends(get_session),
):
    query = text("""
        UPDATE establishment_catalog_item
        SET unit_price = COALESCE(:unit_price, unit_price),
            is_available = COALESCE(:is_available, is_available)
        WHERE establishment_id = :establishment_id
          AND catalog_item_id = :catalog_item_id
        RETURNING establishment_id, catalog_item_id, unit_price, is_available
    """)

    result = await session.execute(query, {
    "establishment_id": establishment_id,
    "catalog_item_id": catalog_item_id,
    **updatecatalog.model_dump(),
    })

    if result.mappings().first() is None:
        raise HTTPException(status_code=404, detail="Позиция каталога не найдена")

    await session.commit()
    return await get_catalog_by_id(establishment_id, catalog_item_id, session)