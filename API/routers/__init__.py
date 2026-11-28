from .employes import router as EmployeeRouter
from fastapi import APIRouter
from .visitors import router as visitors_router
from .groups import router as groups_router
from .visits import router as visits_router
from .department_visit import router as department_visit_router
from .department import router as department_router
from .building import router as building_router
from .animals import router as animals_router
from .serviceestablishment import router as se_router
from .catalog import router as catalog_router
from .service_receipts import router as service_receipts_router
from .zoo_receipts import router as zoo_receipts_router
from .refunds import router as refunds_router
from .finances import router as finances_router
from .analytics import router as analytics_router





v1_router = APIRouter(prefix="/api/v1")

company_router = APIRouter(tags=['Компания и информация о ней'])
company_router.include_router(building_router)
company_router.include_router(department_router)
company_router.include_router(EmployeeRouter)
company_router.include_router(se_router)
company_router.include_router(catalog_router)

about_visitors = APIRouter(tags=['О посетителях'])
about_visitors.include_router(visitors_router)
about_visitors.include_router(groups_router)
about_visitors.include_router(visits_router)


process_router = APIRouter(tags=['Процессы бизнеса'])
process_router.include_router(department_visit_router)
process_router.include_router(animals_router)
process_router.include_router(service_receipts_router)
process_router.include_router(zoo_receipts_router)
process_router.include_router(refunds_router)
process_router.include_router(finances_router)
process_router.include_router(analytics_router)

v1_router.include_router(company_router)
v1_router.include_router(about_visitors)
v1_router.include_router(process_router)


