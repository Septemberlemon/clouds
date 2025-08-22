import re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert as mysql_insert
from datetime import date, datetime

from ..database import get_db
from .. import models, schemas
from .token import get_current_creator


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
    mon_i, day_i = int(mon), int(day)
    try:
        d = date(y, mon_i, day_i)
    except ValueError:
        raise ValueError("文件名中的日期无效（月份/日不合法）")
    return country, phone, password, d


@router.post("/create")
async def create_new_account(file: UploadFile,
                             db: Session = Depends(get_db),
                             current_creator: models.Creators = Depends(get_current_creator)):
    with open(f"/data/disk/{file.filename}", "wb") as f:
        f.write(await file.read())
        country, phone, password, date = get_info_from_filename(file.filename)
        stmt = mysql_insert(models.Accounts).values(
            country=country,
            phone=phone,
            password=password,
            date=date,
            creator_id=current_creator.id,
        )
        stmt = stmt.on_duplicate_key_update(
            password=stmt.inserted.password,
            date=stmt.inserted.date,
            creator_id=stmt.inserted.creator_id,
        )
        db.execute(stmt)
        db.commit()


# @router.delete("/delete/{phone}")
# def delete_account_by_phone(phone: str, db: Session = Depends(get_db)):
#     db_account = db.query(models.Accounts).filter(models.Account.phone == phone).first()
#     if not db_account:
#         raise HTTPException(status_code=404, detail="Account not found")
#     db.delete(db_account)
#     db.commit()
