from pydantic import BaseModel, Field
from typing import Annotated, Literal
from datetime import date


class FilterParams(BaseModel):
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = Field(...)
    tags: list[str] = []


class Token(BaseModel):
    access_token: str
    token_type: str


class GetToken(BaseModel):
    name: str
    password: str


class CreateCreator(BaseModel):
    creator_name: str
    creator_password: str


class RawDataResponse(BaseModel):
    data: str
    type: str


    class Config:
        from_attributes = True
