from fastapi import APIRouter, Depends


router = APIRouter(
    prefix="/ip_config",
    tags=["ip_config"],
)
