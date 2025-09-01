from fastapi import APIRouter, Query, Depends, UploadFile, HTTPException, Body
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert as mysql_insert
from typing import List

from ..database import get_db
from .. import models, schemas
from ..utils.auth import get_current_creator
from ..config.auth_config import *


router = APIRouter(prefix="/raw-data", tags=["raw_data"])


# 提供给脚本端调用
@router.get("/get-data", response_model=List[schemas.RawDataResponse])
def get_data(dtype: str,
             num: Annotated[int | None, Query(le=10)] = 1,
             db: Session = Depends(get_db),
             current_creator: models.Creators = Depends(get_current_creator)):
    results = (db.query(models.RawData)
               .filter(models.RawData.type == dtype,
                       models.RawData.status == "未取走",
                       models.RawData.owner_id == current_creator.id)
               .with_for_update()
               .limit(num)
               .all())
    for result in results:
        result.status = "已取走"
    db.commit()
    if not results:
        return {"message": "无剩余可取余料"}
    return results


# 提供给管理界面，负责上传余料数据文件
@router.post("/upload-data")
async def upload_data(data: UploadFile, db: Session = Depends(get_db),
                      current_creator: models.Creators = Depends(get_current_creator)):
    contents = await data.read()
    lines = contents.decode("utf-8").splitlines()
    type = "email" if "@" in lines[0] and ".com" in lines[0] else "phone"
    data_to_insert = []
    for line in lines:
        if line.strip():
            data_to_insert.append({
                "data": line,
                "type": type,
                "owner_id": current_creator.id,
                "status": "未取走"
            })

    if not data_to_insert:
        return {"message": "No data to insert"}

    try:
        stmt = mysql_insert(models.RawData).prefix_with("IGNORE")
        db.execute(stmt, data_to_insert)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    return {"message": "Data uploaded"}


@router.get("/search")
def search_raw_data(
        status: str | None = None,
        database_name: str | None = "normal",
        data: str | None = None,
        dtype: str | None = None,
        owner_name: str | None = None,
        db: Session = Depends(get_db),
        current_creator: models.Creators = Depends(get_current_creator)):
    if database_name == "normal":
        search_all = False
        if owner_name is None:
            if current_creator.name == ADMINISTRATOR_NAME:
                search_all = True
            else:
                owner_id = current_creator.id
        else:
            if current_creator.name == ADMINISTRATOR_NAME:
                query = db.query(models.Creators).filter(models.Creators.name == owner_name).first()
                if query:
                    owner_id = query.id
                else:
                    return []
            else:
                if owner_name != current_creator.name:
                    raise HTTPException(status_code=403, detail="无法查询他人数据")
                else:
                    owner_id = current_creator.id
        query = db.query(models.RawData)
        if not search_all:
            query = query.filter(models.RawData.owner_id == owner_id)
        if data:
            query = query.filter(models.RawData.data == data)
        if dtype:
            query = query.filter(models.RawData.type == dtype)
        if status:
            query = query.filter(models.RawData.status == status)
        accounts = query.all()
        return accounts
    elif database_name == "anomalous":
        search_all = False
        if owner_name is None:
            if current_creator.name == ADMINISTRATOR_NAME:
                search_all = True
            else:
                owner_id = current_creator.id
        else:
            if current_creator.name == ADMINISTRATOR_NAME:
                query = db.query(models.Creators).filter(models.Creators.name == owner_name).first()
                if query:
                    owner_id = query.id
                else:
                    return []
            else:
                if owner_name != current_creator.name:
                    raise HTTPException(status_code=403, detail="无法查询他人数据")
                else:
                    owner_id = current_creator.id
        query = db.query(models.RawDataAnomalies)
        if not search_all:
            query = query.filter(models.RawDataAnomalies.owner_id == owner_id)
        if data:
            query = query.filter(models.RawDataAnomalies.data == data)
        if dtype:
            if dtype == "double":
                query = query.filter(models.RawDataAnomalies.status == "二次")
            elif dtype == "timeout":
                query = query.filter(models.RawDataAnomalies.status == "接码超时")
        accounts = query.all()
        return accounts
    else:
        raise HTTPException(status_code=404, detail="database not found")


@router.patch("/reset-status")
def reset_raw_data_status(
        new_status: Annotated[str, Body(pattern=r"^(未取走|已取走|注册成功|接码超时|二次号码|高额短信费)$")],
        raw_data: Annotated[str, Body()],
        db: Session = Depends(get_db),
        current_creator: models.Creators = Depends(get_current_creator)):
    raw_data_to_be_refresh = db.query(models.RawData).filter(models.RawData.data == raw_data).first()
    if not raw_data_to_be_refresh:
        raise HTTPException(404, "raw data not found")
    if raw_data_to_be_refresh.owner_id != current_creator.id:
        if current_creator.name != ADMINISTRATOR_NAME:
            raise HTTPException(400, "无权更改他人余料信息")
    if raw_data_to_be_refresh.status == new_status:
        return {"message": f"此余料数据备注已经是{new_status}"}
    raw_data_to_be_refresh.status = new_status
    db.commit()
    return {"message": "余料备注刷新成功"}


@router.post("/upload-anomalous-raw-data")
def upload_anomalous_raw_data(
        anomalous_raw_data: schemas.UploadAnomalousRawData,
        db: Session = Depends(get_db),
        current_creator: models.Creators = Depends(get_current_creator)):
    stmt = mysql_insert(models.RawDataAnomalies).values(
        data=anomalous_raw_data.data,
        status=anomalous_raw_data.status,
        owner_id=current_creator.id,
    )
    stmt = stmt.on_duplicate_key_update(
        status=stmt.inserted.status,
        owner_id=stmt.inserted.owner_id,
    )
    db.execute(stmt)
    db.commit()
    return {"message": "upload anomalous raw data successfully"}
