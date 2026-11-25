from .employes import router as EmployeeRouter
from fastapi import APIRouter
from .visitors import router as visitors_router
from .groups import router as groups_router
from .visits import router as visits_router
from .department_visit import router as department_visit_router
v1_router = APIRouter(prefix="/api/v1")

v1_router.include_router(EmployeeRouter)
v1_router.include_router(visitors_router)
v1_router.include_router(groups_router)
v1_router.include_router(visits_router)
v1_router.include_router(department_visit_router)