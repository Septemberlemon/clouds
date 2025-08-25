from pydantic import BaseModel, Field
from typing import Annotated, Literal
from datetime import date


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


class SearchAccountResponse(BaseModel):
    country: str
    phone: str
    password: str
    date: date
    creator_name: str
