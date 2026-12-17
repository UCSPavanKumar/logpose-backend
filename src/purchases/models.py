import uuid
from datetime import datetime
from sqlalchemy import String,ForeignKey,TIMESTAMP,Integer,text,UniqueConstraint,Float
import sqlalchemy.dialects.postgresql as pg
from sqlmodel import SQLModel,Field,Column
from datetime import date
from sqlalchemy import Date


class Purchases(SQLModel,table=True):
    __tablename__='purchases'
    u_id:uuid.UUID=Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    name:str=Field(sa_column=Column(String,nullable=False))
    quantity:int=Field(sa_column=Column(Integer,nullable=False))
    metric:int=Field(sa_column=Column(String,nullable=False))
    price:float=Field(sa_column=Column(Float,nullable=False))
    purchased_on: date = Field(
        sa_column=Column(Date, nullable=False, server_default=text('now()'))
    )