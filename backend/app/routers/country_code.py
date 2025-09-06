from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(
    prefix="/country_code",
    tags=["country_code"],
)
