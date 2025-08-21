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
def create_new_account(account: schemas.AccountCreate, db: Session = Depends(get_db),
                       current_creator: models.Creators = Depends(get_current_creator)):
    db_account = models.Accounts(
        country=account.country,
        phone=account.phone,
        password=account.password,
        date=account.date,
        creator_id=current_creator.id,
    )
    db.add(db_account)
    db.commit()
    db.refresh(db_account)


# @router.delete("/delete/{phone}")
# def delete_account_by_phone(phone: str, db: Session = Depends(get_db)):
#     db_account = db.query(models.Accounts).filter(models.Account.phone == phone).first()
#     if not db_account:
#         raise HTTPException(status_code=404, detail="Account not found")
#     db.delete(db_account)
#     db.commit()
