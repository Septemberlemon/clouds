from fastapi import APIRouter, Query, Depends
from typing import Annotated
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models, schemas


router = APIRouter(prefix="/raw_data", tags=["raw_data"])


@router.get("/get-data")
def get_data(type: str, num: Annotated[int | None, Query(le=10)] = 1, db: Session = Depends(get_db), ):
    result = (db.query(models.RawData)
              .filter(models.RawData.type == type, models.RawData.is_used == False)
              .limit(num)
              .all())
    return result
