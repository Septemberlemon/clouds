from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Annotated, List
from sqlalchemy import or_, and_
import re

from ..database import get_db
from ..utils.auth import get_current_creator, require_root
from .. import schemas, models
from ..config.auth_config import *


router = APIRouter(
    prefix="/receive-code-token",
    tags=["receive code token"],
)


@router.post("/upload-token")
def upload_token(
        token: Annotated[str, Body(pattern=r"^.+---.+$")],
        username: Annotated[str | None, Body()] = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    if username is None:
        user_id = current_user.id
    else:
        if username != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message", "无法增加他人接码token!"}
            else:
                search_creator = db.query(models.Creators).filter(models.Creators.name == username).first()
                if not search_creator:
                    return {"message": "用户不存在！"}
                user_id = search_creator.id
        else:
            user_id = current_user.id

    query = db.query(models.ReceiveCodeTokens).filter(models.ReceiveCodeTokens.owner_id == user_id,
                                                      models.ReceiveCodeTokens.token == token)
    if query.count() == 0:
        new_token = models.ReceiveCodeTokens(token=token, owner_id=user_id)
        db.add(new_token)
        db.commit()
        db.refresh(new_token)
        return {"message": "接码token增加成功！"}
    else:
        return {"message": "此token已经存在！"}


@router.get("/search-token")
def search_token(
        username: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    search_all = False
    if username is None:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
        else:
            search_id = current_user.id
    else:
        if username != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                raise HTTPException(400, detail="无法查看他人接码token")
            else:
                search_creator = db.query(models.Creators).filter(models.Creators.name == username).first()
                if not search_creator:
                    return {"message": "用户不存在！"}
                search_id = search_creator.id
        else:
            search_id = current_user.id
    query = db.query(
        models.ReceiveCodeTokens.token,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.ReceiveCodeTokens.owner_id == models.Creators.id
    )
    if not search_all:
        query = query.filter(models.ReceiveCodeTokens.owner_id == search_id)
    results = query.all()
    if not results:
        return []
    return [
        {"token": token, "owner_name": owner_name}
        for token, owner_name in results
    ]


@router.delete("/delete")
def delete_token(
        tokens: list[schemas.DeleteReceiveCodeTokenRequest],
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    data_to_be_deleted = []
    for data in tokens:
        token = data.token
        owner_name = data.owner_name
        if owner_name is None:
            owner_id = current_user.id
        else:
            if owner_name != current_user.name:
                if current_user.name != ADMINISTRATOR_NAME:
                    return {"message": "无权删除它人接码token！"}
                else:
                    query = db.query(models.Creators).filter(models.Creators.name == owner_name).first()
                    if not query:
                        return {"message": "用户不存在！"}
                    owner_id = query.id
            else:
                owner_id = current_user.id
        data_to_be_deleted.append({
            "token": token,
            "owner_id": owner_id,
        })

    conditions = [
        and_(models.ReceiveCodeTokens.owner_id == item["owner_id"],
             models.ReceiveCodeTokens.token == item["token"])
        for item in data_to_be_deleted
    ]
    query = db.query(models.ReceiveCodeTokens).filter(and_(*conditions))
    if query.count() != len(data_to_be_deleted):
        return {"message": "数据异常！"}
    try:
        query.delete(synchronize_session=False)
        db.commit()
    except Exception as e:
        db.rollback()
        return {"message": "删除失败！"}
    return {"message": "删除toke成功！"}


def extract(string, order):
    match = re.match(r"^(.+)---(.+)$", string)
    if match:
        return match.group(order)
    raise HTTPException(400, detail="数据错误！")


@router.get("/get-token")
def get_token(
        platform: str | None = None,
        username: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    search_all = False
    if username is None:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
        else:
            search_id = current_user.id
    else:
        if username != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                raise HTTPException(400, detail="无法查看他人接码token")
            else:
                search_creator = db.query(models.Creators).filter(models.Creators.name == username).first()
                if not search_creator:
                    return {"message": "用户不存在！"}
                search_id = search_creator.id
        else:
            search_id = current_user.id
    query = db.query(
        models.ReceiveCodeTokens.token,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.ReceiveCodeTokens.owner_id == models.Creators.id
    )
    if not search_all:
        query = query.filter(models.ReceiveCodeTokens.owner_id == search_id)
    results = query.all()
    if not results:
        return []
    return [
        {"token": extract(token, 2), "owner_name": owner_name}
        for token, owner_name in results if extract(token, 1) == platform or platform is None
    ]
