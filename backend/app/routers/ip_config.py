from fastapi import APIRouter, Depends

from .. import models, schemas
from ..utils.auth import get_current_creator


router = APIRouter(
    prefix="/ip_config",
    tags=["ip_config"],
)


@router.get("/get-ip-config")
def get_ip_config():
    pass


@router.post("/upload-ip-config")
def upload_ip_config():
    pass


@router.get("/search-ip-config")
def search_ip_config():
    pass


@router.delete("/delete-ip-config")
def delete_ip_config():
    pass
