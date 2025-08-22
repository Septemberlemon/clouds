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


router = APIRouter(prefix="/token", tags=["Token"])
SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
ADMINISTRATOR_NAME = "root"
ADMINISTRATOR_PASSWORD = "987654312"

# 这个工具会自动帮你解析 HTTP 请求头里的 Authorization: Bearer xxx
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token/get-token")


# 解析 token，获取当前用户
def get_current_creator(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    creator = db.query(models.Creators).filter(models.Creators.name == username).first()
    if creator is None:
        raise credentials_exception
    return creator


# 权限校验：只有 root 才能调用
def require_root(current_creator: models.Creators = Depends(get_current_creator)):
    if current_creator.name != "root":  # 或者 current_user.role != "root"
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要 root 权限"
        )
    return current_creator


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
