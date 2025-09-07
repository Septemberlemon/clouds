from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import Annotated
from sqlalchemy.dialects.mysql import insert as mysql_insert

from .. import models, schemas
from ..utils.auth import get_current_creator
from ..database import get_db
from ..config.auth_config import *


router = APIRouter(
    prefix="/country-code",
    tags=["country_code"],
)


# 此接口供脚本端调用
@router.get("/get-country-code")
def get_country_code(
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    search_all = False
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权搜索他人国家代码！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
    else:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
    query = db.query(
        models.CountryCode.country_code,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.CountryCode.owner_id == models.Creators.id
    )
    if not search_all:
        query = query.filter(models.CountryCode.owner_id == user_id)
    return [r._asdict() for r in query.all()]


@router.post("/upload-country-code")
def upload_country_code(
        country_code: Annotated[str, Body()],
        user_name: Annotated[str | None, Body()] = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权增加他人国家代码！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name).first()
                if query is None:
                    return {"message": "找不到此用户"}
                user_id = query.id
    query = db.query(models.CountryCode).filter(models.CountryCode.owner_id == user_id)
    # 此处暂时限定每个用户只能有一个国家代码
    if query.count() != 0:
        return {"message": "此用户已有国家代码！"}
    query = query.filter(models.CountryCode.country_code == country_code)
    if query.count() != 0:
        return {"message": "此国家代码已经存在！"}
    stmt = mysql_insert(models.CountryCode).values(
        country_code=country_code,
        owner_id=user_id
    )
    db.execute(stmt)
    db.commit()
    return {"message": "国家代码上传成功！"}


@router.get("/search-country-code")
def search_country_code(
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    search_all = False
    user_id = current_user.id
    if user_name is None:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
    else:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权查询他人国家代码！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
    query = db.query(
        models.CountryCode.country_code,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.Creators.id == models.CountryCode.owner_id
    )
    if not search_all:
        query = query.filter(models.CountryCode.owner_id == user_id)
    if query.count() == 0:
        return []
    return [r._asdict() for r in query.all()]


@router.delete("/delete-country-code")
def delete_country_code(
        country_code: str,
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权删除他人国家代码！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
    query = db.query(models.CountryCode).filter(models.CountryCode.owner_id == user_id,
                                                models.CountryCode.country_code == country_code)
    if query.count() == 0:
        return {"message": "此国家代码不存在！"}

    query.delete(synchronize_session=False)
    db.commit()
    return {"message": "此国家代码已删除！"}


@router.delete("/delete-country-code-batch")
def delete_country_code_batch(
        datas: list[schemas.DeleteCountryCode],
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    datas_to_be_deleted = []
    for data in datas:
        country_code, user_name = data.country_code, data.user_name
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权删除他人国家代码！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
        else:
            user_id = current_user.id
        datas_to_be_deleted.append({"country_code": country_code, "user_id": user_id})

    conditions = [
        and_(models.CountryCode.owner_id == item["user_id"],
             models.CountryCode.country_code == item["country_code"])
        for item in datas_to_be_deleted
    ]
    query = db.query(models.CountryCode).filter(or_(*conditions))
    if query.count() != len(datas_to_be_deleted):
        return {"message": "数据异常！"}
    try:
        query.delete(synchronize_session=False)
        db.commit()
    except Exception as e:
        db.rollback()
        return {"message": "删除失败！"}
    return {"message": "删除国家代码成功！"}
