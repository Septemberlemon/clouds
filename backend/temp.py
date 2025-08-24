# from typing import Union
#
# from fastapi import APIRouter, Depends, HTTPException
# from pydantic import BaseModel
#
# router = APIRouter()
#
#
# class BaseItem(BaseModel):
#     description: str
#     type: str
#
#
# class CarItem(BaseItem):
#     type: str = "car"
#
#
# class PlaneItem(BaseItem):
#     type: str = "plane"
#     size: int
#
#
# items = {
#     "item1": {"description": "All my friends drive a low rider", "type": "car"},
#     "item2": {
#         "description": "Music is my aeroplane, it's my aeroplane",
#         "type": "plane",
#         "size": 5,
#     },
# }
#
#
# @router.get("/items/{item_id}", response_model=PlaneItem | CarItem)
# async def read_item(item_id: str):
#     return items[item_id]
