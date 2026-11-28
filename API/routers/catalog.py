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


@router.post("/", status_code=201, response_model=CatalogItemResponse)
async def create_new_position_catalog(
    new: CatalogItemCreate, session: AsyncSession = Depends(get_session)
):
  try:
    query = text("""
            INSERT INTO catalog_item(name, item_type)
            VALUES(:name, :item_type)
            RETURNING catalog_item_id;
        """)
    result = await session.execute(
        query, {"name": new.name, "item_type": new.item_type.value}
    )
    catalog_item_id = result.scalar_one()

    if new.item_type.value == "service":
      query_add_service = text("""
                INSERT INTO offered_service(catalog_item_id, description, duration_minutes)
                VALUES(:catalog_item_id, :description, :duration_minutes);
            """)
      await session.execute(
          query_add_service,
          {
              "catalog_item_id": catalog_item_id,
              "description": new.description,
              "duration_minutes": new.duration_minutes,
          },
      )
    elif new.item_type.value == "product":
      query_add_product = text("""
                INSERT INTO product(catalog_item_id, description)
                VALUES(:cid, :description);
            """)
      await session.execute(
          query_add_product,
          {"cid": catalog_item_id, "description": new.description},
      )
    else:
      raise HTTPException(status_code=400, detail="Unsupported item type")

    await session.commit()
  except Exception:
    await session.rollback()
    raise

  return await get_catalog_by_id(catalog_item_id, session)



