from fastapi import APIRouter, Depends, HTTPException

from .. import models, schemas
from ..utils.auth import get_current_creator


router = APIRouter(
    prefix="/country_code",
    tags=["country_code"],
)


@router.get("/get-country-code")
def get_country_code():
    pass


@router.post("/upload-country-code")
def upload_country_code():
    pass


@router.get("/search-country-code")
def search_country_code():
    pass


@router.delete("/delete-country-code")
def delete_country_code():
    pass
