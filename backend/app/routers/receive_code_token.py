from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..utils.auth import get_current_creator, require_root
from .. import schemas, models


router = APIRouter(
    prefix="/receive_code_token"
)


@router.post("upload-token")
def upload_token(token: str,
                 db: Session = Depends(get_db),
                 current_user: models.Creators = Depends(get_current_creator)):
    pass


@router.get("get-token")
def get_token(
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(get_current_creator)):
    pass


@router.get("search-token")
def search_token(
        username: str | None = None,
        db: Session = Depends(get_db),
        current_user: models.Creators = Depends(require_root)):
    pass
