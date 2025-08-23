from fastapi import APIRouter, Query, Depends, UploadFile, HTTPException
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert as mysql_insert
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


@router.post("/upload-data")
async def upload_data(data: UploadFile, db: Session = Depends(get_db),
                      current_creator: models.Creators = Depends(get_current_creator)):
    contents = await data.read()
    lines = contents.decode("utf-8").splitlines()
    type = "email" if "@" in lines[0] and ".com" in lines[0] else "phone"
    data_to_insert = []
    for line in lines:
        if line.strip():
            data_to_insert.append({
                "data": line,
                "type": type,
                "is_used": False,
                "owner_id": current_creator.id,
            })

    if not data_to_insert:
        return {"message": "No data to insert"}

    try:
        stmt = mysql_insert(models.RawData).prefix_with("IGNORE")
        db.execute(stmt, data_to_insert)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    return {"message": "Data uploaded"}
