from sqlalchemy import Column, Integer, String, Date, Boolean
from sqlalchemy.orm import relationship
from .database import Base


class Accounts(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    country = Column(String(10), nullable=False)
    phone = Column(String(21), nullable=False, unique=True)
    password = Column(String(21), nullable=False)
    date = Column(Date, nullable=False)
    creator_id = Column(Integer, nullable=False)
    creator = relationship(
        "Creators",  # 目标模型的名字
        primaryjoin="models.Accounts.creator_id == models.Creators.id",  # 明确的连接条件，就像 SQL 的 ON 子句
        foreign_keys="[models.Accounts.creator_id]"  # 告诉 SQLAlchemy 哪个字段是“扮演”外键角色的
    )

    # 这个 property 保持不变，它依然非常有用
    @property
    def creator_name(self) -> str | None:
        # 这里的 if self.creator 变得更加重要，因为无法保证 creator_id 一定有效
        return self.creator.name if self.creator else None


class Creators(Base):
    __tablename__ = "creators"
    id = Column(Integer, primary_key=True)
    name = Column(String(20), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    created_at = Column(Date, nullable=False)
    status = Column(Boolean, nullable=False, default=True)


class RawData(Base):
    __tablename__ = "raw_data"
    id = Column(Integer, primary_key=True)
    data = Column(String(255), nullable=False, unique=True)
    type = Column(String(20), nullable=False)
    owner_id = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)


class ReceiveCodeTokens(Base):
    __tablename__ = "receive_code_tokens"
    id = Column(Integer, primary_key=True)
    token = Column(String(255), nullable=False)
    owner_id = Column(Integer, nullable=False)


class CountryCode(Base):
    __tablename__ = "country_code"
    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, nullable=False)
    country_code = Column(String(10), nullable=False, unique=True)


class IpConfig(Base):
    __tablename__ = "ip_config"
    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, nullable=False)
    ip_config = Column(String(255), nullable=False)
