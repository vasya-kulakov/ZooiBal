from typing import Annotated, Any, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.serviceEstablishment import *

router = APIRouter(tags=['Каталог'], prefix='/catalog')

@router.get('/', status_code=200, response_model=List[CatalogItemResponse])
async def get_catalog(session: AsyncSession = Depends(get_session)):
    query = text('''SELECT * FROM v_catalog_itemservice''')

    ans = await session.execute(query)

    return ans.mappings().all()

@router.get('/{catalog_item_id}', status_code=200, response_model=CatalogItemResponse)
async def get_catalog_by_id(catalog_item_id: int, session: AsyncSession = Depends(get_session)):
    query = text('''SELECT * FROM v_catalog_itemservice WHERE catalog_item_id = :cid''')

    ans = await session.execute(query, {'cid': catalog_item_id})
    
    to_send = ans.mappings().first()
    if not to_send:
        raise HTTPException(status_code=404, detail=f'{catalog_item_id=} не  существует')
    return to_send


@router.post('/', status_code=201, response_model=CatalogItemResponse)
async def create_new_position_catalog(new: CatalogItemCreate, session: AsyncSession = Depends(get_session)):
    data = new.model_dump()

    query = text('''
    INSERT INTO 
    
    
    
    ''')

