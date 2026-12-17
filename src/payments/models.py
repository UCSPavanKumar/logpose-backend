
from sqlalchemy import String,Integer,ForeignKey,UniqueConstraint,text,Float
from sqlmodel import Column,Field,SQLModel
import uuid
import sqlalchemy.dialects.postgresql as pg
from datetime import date
from sqlalchemy import Date

class Payment(SQLModel,table=True):
    pay_id:uuid.UUID=Field(
            sa_column=Column(
                pg.UUID(as_uuid=True),
                nullable=False,
                primary_key=True,
                default=uuid.uuid4
            )
        )
    amount:float=Field(sa_column=Column(Float,nullable=False))
    pg_ref_id:str=Field(sa_column=Column(String,nullable=True))
    pg_status:str=Field(sa_column=Column(String,nullable=False))