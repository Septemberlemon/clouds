from fastapi import APIRouter, Query, Depends
from typing import Annotated
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas
from ..utils.auth import get_current_creator


router = APIRouter(prefix="/raw_data", tags=["raw_data"])


@router.get("/get-data", response_model=List[schemas.RawDataResponse])
def get_data(dtype: str,
             num: Annotated[int | None, Query(le=10)] = 1,
             db: Session = Depends(get_db),
             current_creator: models.Creators = Depends(get_current_creator)):
    results = (db.query(models.RawData)
               .filter(models.RawData.type == dtype,
                       models.RawData.is_used == False,
                       models.RawData.owner_id == current_creator.id)
               .with_for_update()
               .limit(num)
               .all())
    for result in results:
        result.is_used = True
    db.commit()
    return results
