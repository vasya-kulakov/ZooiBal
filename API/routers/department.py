from fastapi import APIRouter, HTTPException, Depends
from Database.db_conn import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, func, select
from typing import List
from API.schemas.department import *

router = APIRouter(tags=["Подразделения"], prefix="/departments")


@router.get('/', status_code=200, response_model=List[DepartmentResponse])
async def get_all_departments(session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM department d")
    result = await session.execute(query)
    return result.mappings().all()

@router.get('/{department_id}', status_code=200, response_model=DepartmentResponse)
async def get_department_by_id(department_id: int, session: AsyncSession = Depends(get_session)):
    query = text("SELECT * FROM department d WHERE d.department_id = :department_id")
    result = await session.execute(query, {"department_id": department_id})
    department = result.mappings().first()
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department

@router.post('/', status_code=201, response_model=DepartmentResponse)
async def create_department(department: DepartmentCreate, session: AsyncSession = Depends(get_session)):
    query = text("""INSERT INTO department 
        (building_id, name, department_type)
    VALUES (:building_id, :name, :department_type) RETURNING department_id""")
    params = department.dict()
    params["department_type"] = department.department_type.value
    result = await session.execute(query, params)
    department_id = result.scalar_one()
    pre_query = text(f"INSERT INTO {department.department_type.value}_department(department_id) VALUES (:department_id)")
    await session.execute(pre_query, {"department_id": department_id})
    await session.commit()
    return await get_department_by_id(department_id, session)

@router.patch('/{department_id}', status_code=200, response_model=DepartmentResponse)
async def update_department(department_id: int, department: DepartmentUpdate, session: AsyncSession = Depends(get_session)):
    old_department_query = await get_department_by_id(department_id, session)
    old_department = old_department_query["department_type"]
    query = text("""UPDATE department 
    SET building_id = COALESCE(:building_id, building_id), 
        name = COALESCE(:name, name), 
        department_type = COALESCE(:department_type, department_type) 
    WHERE department_id = :department_id RETURNING department_id""")
    params = department.dict()
    params["department_type"] = department.department_type.value if department.department_type else None
    result = await session.execute(query, {**params, "department_id": department_id})
    if department.department_type is not None:
        del_query = text(f"""DELETE FROM {old_department}_department WHERE department_id = :department_id""")
        await session.execute(del_query, {"department_id": department_id})
        add_query = text(f"""INSERT INTO {department.department_type.value}_department(department_id) VALUES (:department_id)""")
        await session.execute(add_query, {"department_id": department_id})
    await session.commit()

    return await get_department_by_id(department_id, session)


@router.get('/{department_id}/employees', status_code=200)
async def get_department_employees(department_id: int, session: AsyncSession = Depends(get_session)):
    query = text("""
    SELECT name, first_name, last_name, middle_name, phone, email, hire_date
    FROM v_department_employees
    WHERE department_id = :department_id
    """)
    params = {"department_id": department_id}
    result = await session.execute(query, params)
    return result.mappings().all()


@router.post('/{department_id}/employees', status_code=201)
async def add_new_employee(department_id: int, employee_id: int, 
    session: AsyncSession = Depends(get_session)):
    query = text("""INSERT INTO department_employee (department_id, employee_id) 
    VALUES (:department_id, :employee_id)""")
    params = {"department_id": department_id, "employee_id": employee_id}
    await session.execute(query, params)
    await session.commit();
        
    return await get_department_employees(department_id, session)


@router.get('/{department_id}/chief', status_code=200)
async def show_department_chief(department_id: int, session: AsyncSession = Depends(get_session)):
    query = text("""
    SELECT e.employee_id, e.first_name, e.last_name, e.middle_name, e.phone, e.email
    FROM department_chief dc
    JOIN employee e ON dc.employee_id = e.employee_id
    WHERE dc.department_id = :department_id
    """)
    params = {"department_id": department_id}
    result = await session.execute(query, params)
    chief = result.mappings().first()
    if not chief:
        raise HTTPException(status_code=404, detail="Chief not found for this department")
    return chief


@router.post('/{department_id}/chief', status_code=201)
async def update_department_chief(chief_update: DepartmentChiefUpdate, session: AsyncSession = Depends(get_session)):
    check_query = text("SELECT 1 FROM department_chief WHERE department_id = :department_id")
    check_ans = await session.execute(check_query, {"department_id": chief_update.department_id})
    if check_ans.scalar_one_or_none() is None:
        insert_query = text("INSERT INTO department_chief (department_id, employee_id) VALUES (:department_id, :employee_id)")
        await session.execute(insert_query, {"department_id": chief_update.department_id, "employee_id": chief_update.employee_id})
    else:
        update_query = text("UPDATE department_chief SET employee_id = :employee_id WHERE department_id = :department_id")
        await session.execute(update_query, {"employee_id": chief_update.employee_id, "department_id": chief_update.department_id})
    await session.commit()
    return await show_department_chief(chief_update.department_id, session)


@router.get('/by_department_type/{department_type}', status_code=200)
async def show_animals_by_department_type(department_type: type_of_department, session: AsyncSession = Depends(get_session)):
    query = text("""
    SELECT * FROM animal a
    JOIN department d ON a.department_id = d.department_id
    WHERE d.department_type = :department_type
    """)
    params = {"department_type": department_type.value}
    result = await session.execute(query, params)
    return result.mappings().all()