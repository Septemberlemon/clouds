from pydantic import BaseModel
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
