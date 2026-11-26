from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from Database.db_conn import get_session
from API.schemas.employes import *
from .depends import check_enum_specialization, check_now_specialization


router = APIRouter(prefix='/employees', tags=['Сотрудники'])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get('/', status_code=200, response_model=List[EmployeeResponse])
async def get_employees(session: SessionDep):
    ans = await session.execute(text(
    '''SELECT * FROM v_employee_specialization
    '''))
    return ans.mappings().all()


@router.get('/{employee_id}', status_code=200, response_model=EmployeeResponse)
async def employee_by_id(employee_id: int, session: SessionDep):
    ans = await session.execute(text(
    '''SELECT * FROM v_employee_specialization WHERE employee_id = :employee_id
    '''
    ), {"employee_id": employee_id})

    if ans.rowcount == 0:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")

    return ans.mappings().first()


@router.post("/", status_code=201, response_model=EmployeeResponse)
async def create_new_employee(
    employee: EmployeeCreate,
    specialization: SpecializationList,
    session: SessionDep,
):
    """Добавление сотрудника, согласно транзакции и бизнес-правилу — нет сотрудника без специализации."""
    clean_data = employee.model_dump(exclude_none=True)

    columns = ", ".join(clean_data.keys())
    placeholders = ", ".join(f":{key}" for key in clean_data.keys())

    query = text(
        f"INSERT INTO employee ({columns}) VALUES ({placeholders}) RETURNING"
        " employee_id"
    )
    result = await session.execute(query, clean_data)
    employee_id = result.scalar_one()

    insert_query_specialization = text(
        f"INSERT INTO {specialization.value} (employee_id) VALUES"
        " (:employee_id)"
    )
    await session.execute(
        insert_query_specialization, {"employee_id": employee_id}
    )

    await session.commit()

    return await employee_by_id(employee_id, session)


@router.patch(
    "/{employee_id}",
    response_model=EmployeeResponse,
    status_code=200,
    dependencies=[Depends(employee_by_id)],
)
async def change_smthg_employee(
    employee_id: int, change_smth: EmployeeUpdate, session: SessionDep
):

    update_data = change_smth.model_dump(exclude_unset=True)

    if not update_data:
        return await employee_by_id(employee_id, session)

    set_clause = ", ".join(f"{key} = :{key}" for key in update_data.keys())

    update_data["employee_id"] = employee_id

    query = text(f"""
        UPDATE employee
        SET {set_clause}
        WHERE employee_id = :employee_id
        RETURNING *
    """)

    result = await session.execute(query, update_data)
    await session.commit()

    return await employee_by_id(employee_id, session)


@router.put(
    "/{employee_id}/specialization_change",
    status_code=200,
    response_model=EmployeeResponse,
    dependencies=[Depends(employee_by_id)],
)
async def change_specialization(
    employee_id: int,
    specialization: SpecializationList,
    session: SessionDep,
    now_spec: SpecializationList = Depends(check_now_specialization),
):
    new_table = specialization.value
    old_table = now_spec

    if old_table == new_table:
        return await employee_by_id(employee_id, session)

    query_delete = text(
        f"DELETE FROM {old_table} WHERE employee_id = :employee_id"
    )
    await session.execute(query_delete, {"employee_id": employee_id})

    query_add = text(
        f"INSERT INTO {new_table} (employee_id) VALUES (:employee_id)"
    )
    await session.execute(query_add, {"employee_id": employee_id})
    await session.commit()

    return await employee_by_id(employee_id, session)

    
@router.get('/by_specialization/{specialization}', status_code=200)
async def get_employees_by_specialization(specialization: SpecializationList, session: SessionDep):
    """Получение сотрудников по специализации"""
    table_name = specialization.value
    query = text(f"""
        SELECT e.employee_id, e.first_name, e.last_name, e.middle_name, e.hire_date, e.salary
        FROM employee e
        JOIN {table_name} s ON e.employee_id = s.employee_id
    """)
    result = await session.execute(query)
    return result.mappings().all()