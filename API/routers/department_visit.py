from fastapi import APIRouter, HTTPException, Depends
from Database.db_conn import get_session
from API.shemas.department_visit import *
from .depends import (
    validation_check_exist,
    )
from .visits import active_session_id

router = APIRouter()