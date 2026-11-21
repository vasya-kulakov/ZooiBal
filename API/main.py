from fastapi import FastAPI
from API.routers.__init__ import v1_router
app = FastAPI()

app.include_router(v1_router)