from sqlalchemy import Column, Integer, String, Date
from .database import Base


class Accounts(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String(10), nullable=False)
    phone = Column(String(21), nullable=False, index=True)
    password = Column(String(21), nullable=False)
    date = Column(Date, nullable=False)
    creator_id = Column(Integer, nullable=False)


class Creators(Base):
    __tablename__ = "creators"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(10), nullable=False)
    password = Column(String(255), nullable=False)
