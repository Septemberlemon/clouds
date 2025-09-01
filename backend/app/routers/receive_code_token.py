from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..utils.auth import get_current_creator, require_root
from .. import schemas, models


router = APIRouter(
    prefix="/receive_code_token"
)


@router.post("upload-token")
def upload_token(
        token: str,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    query = db.query(models.ReceiveCodeTokens).filter(models.ReceiveCodeTokens.id == current_user.id,
                                                      models.ReceiveCodeTokens.token == token)
    if query.count() == 0:
        new_token = models.ReceiveCodeTokens(id=current_user.id, token=token)
        db.add(new_token)
        db.commit()
        db.refresh(new_token)
    else:
        raise HTTPException(400, detail="Token already exists")


@router.get("get-token")
def get_token(
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    query = db.query(models.ReceiveCodeTokens).filter(models.ReceiveCodeTokens.id == current_user.id)
    tokens = query.all()
    if not tokens:
        raise HTTPException(404, detail="Token not found")
    return tokens


@router.get("search-token")
def search_token(
        username: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(require_root)):
    if username is None:
        query = db.query(models.ReceiveCodeTokens)
    else:
        query = db.query(models.Creators).filter(models.Creators.name == username)
        if query:
            search_id = query.first().id
        else:
            raise HTTPException(404, detail="User not found")
        query = db.query(models.ReceiveCodeTokens).filter(models.ReceiveCodeTokens.id == search_id)
    tokens = query.all()
    if not tokens:
        raise HTTPException(404, detail="Token not found")
    return tokens
