from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from ..database import get_db
from .. import models, schemas
from ..config.auth_config import *
from ..config.auth_config import *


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
    if not creator.status:
        raise credentials_exception
    return creator


# 权限校验：只有 root 才能调用
def require_root(current_creator: models.Creators = Depends(get_current_creator)):
    if current_creator.name != ADMINISTRATOR_NAME:  # 或者 current_user.role != "root"
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要 root 权限"
        )
    return current_creator
