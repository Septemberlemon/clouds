from fastapi import APIRouter, Depends, HTTPException
import jwt
from datetime import datetime, timedelta, UTC
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt  # pip install python-jose
from sqlalchemy.orm import Session
from starlette import status

from ..database import get_db
from .. import schemas, models
from ..utils.hash_password import *
from ..config.auth_config import *
from ..utils.auth import require_root


router = APIRouter(prefix="/token", tags=["Token"])


@router.post("/get-token", response_model=schemas.Token)
def get_token(creator: schemas.GetToken, db: Session = Depends(get_db)):
    db_creator = db.query(models.Creators).filter(models.Creators.name == creator.name).first()
    if not db_creator:
        raise HTTPException(status_code=404, detail="Creator not found")
    if not verify_password(creator.password, db_creator.password):
        raise HTTPException(status_code=401, detail="Incorrect password")
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": creator.name, "exp": expire}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return schemas.Token(access_token=token, token_type="Bearer")


@router.post("/create-creator")
def create_creator(data: schemas.CreateCreator, db: Session = Depends(get_db),
                   current_user: models.Creators = Depends(require_root)):
    db_creator = models.Creators(name=data.creator_name, password=get_password_hash(data.creator_password))
    db.add(db_creator)
    db.commit()
    db.refresh(db_creator)
