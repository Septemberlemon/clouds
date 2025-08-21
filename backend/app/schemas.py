from pydantic import BaseModel
from datetime import date


class AccountCreate(BaseModel):
    country: str
    phone: str
    password: str
    date: date


class Token(BaseModel):
    access_token: str
    token_type: str


class GetToken(BaseModel):
    name: str
    password: str


class CreateCreator(BaseModel):
    creator_name: str
    creator_password: str
