from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Annotated
from datetime import date

from .. import schemas, models
from ..database import get_db
from ..utils.auth import require_root, get_current_creator
from ..utils.hash_password import get_password_hash
from ..config.auth_config import *


router = APIRouter(prefix="/users", tags=["users"])


@router.post("/create")
def create_user(data: schemas.CreateCreator, db: Session = Depends(get_db),
                current_user: models.Creators = Depends(require_root)):
    query = db.query(models.Creators).filter(models.Creators.name == data.creator_name)
    if query.count() == 0:
        db_creator = models.Creators(
            name=data.creator_name,
            password=get_password_hash(data.creator_password),
            created_at=date.today(),
            status=True,
        )
        db.add(db_creator)
        db.commit()
        db.refresh(db_creator)
    else:
        raise HTTPException(status_code=400, detail="User already exists")


@router.get("/search", response_model=list[schemas.SearchUserResponse])
def search_user(
        name: Annotated[str | None, Query(pattern=r"[a-zA-Z0-9]+$")] = None,
        status: Annotated[bool | None, Query()] = None,
        date_begin: Annotated[date | None, Query()] = None,
        date_end: Annotated[date | None, Query()] = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(require_root)
):
    query = db.query(models.Creators)

    # If 'name' parameter is provided, filter by 'name'
    if name:
        query = query.filter(models.Creators.name == name)
    if status is not None:
        query = query.filter(models.Creators.status == status)
    if date_begin:
        query = query.filter(models.Creators.created_at >= date_begin)
    if date_end:
        query = query.filter(models.Creators.created_at <= date_end)

    # Explicitly join the 'Accounts' table
    query = query.outerjoin(models.Accounts, models.Accounts.creator_id == models.Creators.id)

    # Group by the 'Creators' id and count the number of accounts
    query = query.group_by(models.Creators.id).add_columns(
        func.count(models.Accounts.id).label("num_accounts")
    )

    # Execute the query
    results = query.all()

    # If no creators are found, return an empty list
    if not results:
        return []

    # Format the response
    return [
        schemas.SearchUserResponse(
            name=result[0].name,
            created_at=result[0].created_at,
            status=result[0].status,
            num_accounts=result[1]  # The count of accounts for each creator
        )
        for result in results
    ]


@router.patch("/ban-user")
def ban_user(name: Annotated[str, Query(pattern=r"[a-zA-Z0-9]+$")],
             db: Session = Depends(get_db),
             current_user: models.Creators = Depends(require_root)):
    user_to_ban = db.query(models.Creators).filter(models.Creators.name == name).first()
    if not user_to_ban:
        raise HTTPException(status_code=400, detail="User does not exist")
    if not user_to_ban.status:
        raise HTTPException(status_code=400, detail="User has already been banned")
    user_to_ban.status = False
    db.commit()
    return {"message": "User has been banned"}


@router.patch("/unban-user")
def unban_user(name: Annotated[str, Query(pattern=r"[a-zA-Z0-9]+$")],
               db: Session = Depends(get_db),
               current_user: models.Creators = Depends(require_root)):
    user_to_unban = db.query(models.Creators).filter(models.Creators.name == name).first()
    if not user_to_unban:
        raise HTTPException(status_code=400, detail="User does not exist")
    if user_to_unban.status:
        raise HTTPException(status_code=400, detail="User has not been banned")
    user_to_unban.status = True
    db.commit()
    return {"message": "User has been unbanned"}


@router.get("/is-root")
def is_root(db: Session = Depends(get_db), current_user: models.Creators = Depends(get_current_creator)):
    if current_user.name == ADMINISTRATOR_NAME:
        return True
    return False
