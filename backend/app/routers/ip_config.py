from sqlalchemy import and_, or_
from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session
from typing import Annotated
from sqlalchemy.dialects.mysql import insert as mysql_insert

from .. import models, schemas
from ..utils.auth import get_current_creator
from ..config.auth_config import *
from ..database import get_db


router = APIRouter(
    prefix="/ip-config",
    tags=["ip_config"],
)


# 此接口专供脚本端调用
@router.get("/get-ip-config")
def get_ip_config(
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator), ):
    search_all = False
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权搜索他人ip配置！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "此用户不存在！"}
                user_id = query.first().id
    else:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
    query = db.query(
        models.IpConfig.ip_config,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.Creators.id == models.IpConfig.owner_id
    )
    if not search_all:
        query = query.filter(models.IpConfig.owner_id == user_id)
    return [r._asdict() for r in query.all()]


@router.post("/upload-ip-config")
def upload_ip_config(
        ip_config: Annotated[str, Body()],
        user_name: Annotated[str | None, Body()] = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权增加他人ip配置！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
    query = db.query(models.IpConfig).filter(models.IpConfig.owner_id == user_id)
    # 暂时限定每名用户只能有一个ip配置
    if query.count() != 0:
        return {"message": "此用户已有ip配置！"}
    query = query.filter(models.IpConfig.ip_config == ip_config)
    if query.count() != 0:
        return {"message": "此ip配置已存在！"}
    stmt = mysql_insert(models.IpConfig).values(
        ip_config=ip_config,
        owner_id=user_id,
    )
    db.execute(stmt)
    db.commit()
    return {"message": "增添ip配置成功！"}


@router.get("/search-ip-config")
def search_ip_config(
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    search_all = False
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权搜索他人ip配置！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "此用户不存在！"}
                user_id = query.first().id
    else:
        if current_user.name == ADMINISTRATOR_NAME:
            search_all = True
    query = db.query(
        models.IpConfig.ip_config,
        models.Creators.name.label("owner_name")
    ).join(
        models.Creators, models.Creators.id == models.IpConfig.owner_id
    )
    if not search_all:
        query = query.filter(models.IpConfig.owner_id == user_id)
    return [r._asdict() for r in query.all()]


@router.delete("/delete-ip-config")
def delete_ip_config(
        ip_config: str,
        user_name: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    user_id = current_user.id
    if user_name is not None:
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权删除他人ip配置！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
    query = db.query(models.IpConfig).filter(models.IpConfig.owner_id == user_id,
                                             models.IpConfig.ip_config == ip_config)
    if query.count() == 0:
        return {"message": "此ip配置不存在！"}
    query.delete(synchronize_session=False)
    db.commit()
    return {"message": "ip配置删除成功！"}


@router.delete("/delete-ip-config-batch")
def delete_ip_config_batch(
        datas: list[schemas.DeleteIpConfig],
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    datas_to_be_deleted = []
    for data in datas:
        ip_config, user_name = data.ip_config, data.owner_name
        if user_name != current_user.name:
            if current_user.name != ADMINISTRATOR_NAME:
                return {"message": "无权删除他人ip配置！"}
            else:
                query = db.query(models.Creators).filter(models.Creators.name == user_name)
                if query.count() == 0:
                    return {"message": "找不到此用户！"}
                user_id = query.first().id
        else:
            user_id = current_user.id
        datas_to_be_deleted.append({"ip_config": ip_config, "user_id": user_id})
    conditions = [
        and_(models.IpConfig.ip_config == data["ip_config"], models.IpConfig.owner_id == data["user_id"])
        for data in datas_to_be_deleted
    ]
    query = db.query(models.IpConfig).filter(or_(*conditions))
    if query.count() != len(datas_to_be_deleted):
        return {"message": "数据异常！"}
    try:
        query.delete(synchronize_session=False)
        db.commit()
    except Exception as e:
        db.rollback()
        return {"message": str(e)}
    return {"message": "删除ip配置成功！"}
