from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models, schemas
from .token import get_current_creator


router = APIRouter(
    prefix="/account",
    tags=["Account"],
)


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
