from fastapi import FastAPI, Request
from API.routers.__init__ import v1_router
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
app = FastAPI()

app.include_router(v1_router)

@app.exception_handler(IntegrityError)
async def integrity_exception_handler(request: Request, exc: IntegrityError):
    # Проверяем код ошибки PostgreSQL (23503 — нарушение foreign key)
    pgcode = getattr(exc.orig, "pgcode", None) or getattr(exc.orig, "sqlstate", None)
    sqlstate = getattr(exc.orig, "sqlstate", None)

    if pgcode == "23503":
        # Можно достать детали ошибки из драйвера (например, asyncpg или psycopg)
        detail = getattr(exc.orig, "detail", None) or str(exc.orig)
        return JSONResponse(
            status_code=400, # или 409 Conflict / 422 Unprocessable Entity
            content={
                "error": "Foreign key constraint violation",
                "message": "Указанная связанная запись не существует или на неё есть ссылки.",
                "details": detail,
            },
        )
    
    if sqlstate == "P0001":
        return JSONResponse(
            status_code=422,
            content={
                "error": "Error trigger",
                "message": str(exc.orig),
            },
        )
    return JSONResponse(
        status_code=400,
        content={"error": "Database integrity error", "details": str(exc.orig)},
    )