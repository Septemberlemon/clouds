import re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, Header, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.dialects.mysql import insert as mysql_insert
from datetime import date, datetime
from shutil import copyfileobj
from typing import Annotated
import hashlib
import zipfile
from fastapi.concurrency import run_in_threadpool

from ..database import get_db
from .. import models, schemas
from ..utils.auth import get_current_creator
from ..config.auth_config import *


router = APIRouter(
    prefix="/account",
    tags=["Account"],
)


def get_info_from_filename(filename: str) -> tuple[str, str, str, date]:
    """
    从文件名中解析 (country, phone, password, date)
    filename: 原始文件名，包含扩展名
    """
    name = Path(filename).stem  # 去扩展名
    FILENAME_RE = re.compile(r"^([A-Za-z]+)(\d+)-([^-]+)-(\d{1,2})\.(\d{1,2})$")
    m = FILENAME_RE.match(name)
    if not m:
        raise ValueError("文件名格式不符合：<国家字母><手机号数字>-<密码>-<月>.<日>")

    country, phone, password, mon, day = m.groups()
    y = datetime.now().year  # 加上系统年份
    if datetime.now().month < int(mon):
        y -= 1
    elif datetime.now().month == int(mon):
        if datetime.now().day < int(day):
            y -= 1
    mon_i, day_i = int(mon), int(day)
    try:
        d = date(y, mon_i, day_i)
    except ValueError:
        raise ValueError("文件名中的日期无效（月份/日不合法）")
    return country, phone, password, d


@router.post("/create")
async def create_new_account(file: UploadFile,
                             x_content_md5: Annotated[str | None, Header()] = None,
                             db: Session = Depends(get_db),
                             current_creator: models.Creators = Depends(get_current_creator)):
    if x_content_md5:
        hash_md5 = hashlib.md5()
        while chunk := await file.read(4096):
            hash_md5.update(chunk)
        await file.seek(0)
        if x_content_md5 != hash_md5.hexdigest():
            raise HTTPException(status_code=400, detail="md5校验失败")
    country, phone, password, date = get_info_from_filename(file.filename)
    path = Path(f"/data/disk/upload/{str(date).replace('-', '.')}/{current_creator.name}/{file.filename}")

    response_body = {"message": "覆盖成功"} if path.exists() else {"message": "上传成功"}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        copyfileobj(file.file, f)

    stmt = mysql_insert(models.Accounts).values(
        country=country,
        phone=phone,
        password=password,
        date=date,
        creator_id=current_creator.id,
    )
    stmt = stmt.on_duplicate_key_update(
        country=stmt.inserted.country,
        password=stmt.inserted.password,
        date=stmt.inserted.date,
        creator_id=stmt.inserted.creator_id,
    )
    db.execute(stmt)
    db.commit()
    return response_body


# 备份包的筛选接口
@router.get("/search", response_model=list[schemas.SearchAccountResponse])
def search_accounts(
        country: str | None = None,
        phone: str | None = None,
        date_begin: Annotated[date | None, Query(alias="date-begin")] = None,
        date_end: Annotated[date | None, Query(alias="date-end")] = None,
        search_name: Annotated[str | None, Query(alias="search-name")] = None,
        db: Session = Depends(get_db),
        current_creator: models.Creators = Depends(get_current_creator)):
    search_all = False
    if search_name is None:
        if current_creator.name == ADMINISTRATOR_NAME:
            search_all = True
        else:
            search_id = current_creator.id
    else:
        if current_creator.name == ADMINISTRATOR_NAME:
            query = db.query(models.Creators).filter(models.Creators.name == search_name).first()
            if query:
                search_id = query.id
            else:
                return []
        else:
            if search_name != current_creator.name:
                raise HTTPException(status_code=403, detail="无法查询他人数据")
            else:
                search_id = current_creator.id
    query = db.query(models.Accounts).options(joinedload(models.Accounts.creator))
    if not search_all:
        query = query.filter(models.Accounts.creator_id == search_id)
    if country:
        query = query.filter(models.Accounts.country == country)
    if phone:
        query = query.filter(models.Accounts.phone == phone)
    if date_begin:
        query = query.filter(models.Accounts.date >= date_begin)
    if date_end:
        query = query.filter(models.Accounts.date <= date_end)
    accounts = query.all()
    return accounts


def compress_files(files, output_path):
    try:
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file in files:
                zf.write(file, arcname=file.name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while compressing file, {str(e)}")


@router.post("/download-backups")
async def download_accounts(
        accounts_list: list[schemas.DownloadAccountsRequest],
        db: Session = Depends(get_db),
        current_creator: models.Creators = Depends(get_current_creator)):
    files_to_download = []
    for account in accounts_list:
        file_path = Path(f"/data/disk/upload/"
                         f"{str(account.date).replace('-', '.')}/"
                         f"{account.name if current_creator.name == ADMINISTRATOR_NAME else current_creator.name}/"
                         f"{account.country}{account.phone}-{account.password}"
                         f"-{int(account.date.month)}.{int(account.date.day)}.zip")
        if file_path.exists():
            files_to_download.append(file_path)
        else:
            raise HTTPException(404, detail="file not found")

    output_path = Path(f"/data/disk/pack/{current_creator.name}-{str(datetime.now()).replace(' ', '-')}-backups.zip")
    await run_in_threadpool(compress_files, files_to_download, output_path)
    return {"message": "files successfully compressed",
            "link": f"http://backend1.yunznkj.com/down/pack/{str(output_path.name)}"}
