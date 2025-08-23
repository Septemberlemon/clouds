from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import schemas, models
from ..database import get_db
from ..utils.auth import require_root, get_current_creator
from ..utils.hash_password import get_password_hash


router = APIRouter(prefix="/users", tags=["users"])


@router.post("/create")
def create_user(data: schemas.CreateCreator, db: Session = Depends(get_db),
                current_user: models.Creators = Depends(require_root)):
    query = db.query(models.Creators).filter(models.Creators.name == data.name)
    if query.count() == 0:
        db_creator = models.Creators(name=data.creator_name, password=get_password_hash(data.creator_password))
        db.add(db_creator)
        db.commit()
        db.refresh(db_creator)
    else:
        raise HTTPException(status_code=400, detail="User already exists")
