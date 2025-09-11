from pydantic import BaseModel, Field
from typing import Annotated, Literal
from datetime import date


class Token(BaseModel):
    access_token: str
    token_type: str


class GetToken(BaseModel):
    name: str = Field(..., pattern=r"[A-Za-z0-9]+$")
    password: str = Field(..., pattern=r"[A-Za-z0-9]+$")


class CreateCreator(BaseModel):
    creator_name: str = Field(..., pattern=r"[A-Za-z0-9]+$")
    creator_password: str = Field(..., pattern=r"[A-Za-z0-9]+$")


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


class SearchUserResponse(BaseModel):
    name: str
    created_at: date
    status: bool
    num_accounts: int


class UploadAnomalousRawData(BaseModel):
    data: str
    status: str


class DownloadAccountsRequest(BaseModel):
    name: str
    date: date
    country: str
    phone: str
    password: str


class ChangeRawDataStatus(BaseModel):
    raw_data: str
    new_status: str = Field(..., pattern=r"^(未取走|已取走|注册成功|接码超时|二次号码|高额短信费)$")


class DeleteReceiveCodeTokenRequest(BaseModel):
    token: str
    owner_name: str


class DeleteCountryCode(BaseModel):
    country_code: str
    user_name: str


class DeleteIpConfig(BaseModel):
    ip_config: str
    owner_name: str


class DeleteRawData(BaseModel):
    raw_data: str
    status: str
    owner_id: int
