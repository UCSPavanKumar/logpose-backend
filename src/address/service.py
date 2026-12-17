from .schemas import AddressAddSchema,AddressUpdateSchema
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Address
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from sqlmodel import select
class AddressService:
    async def check_if_addr_exists(self,addr_id:str,session):
        stmt = select(Address).where(Address.addr_id==addr_id)
        result = await session.exec(stmt)
        return result.first()
    
    async def add_address(self,addr:AddressAddSchema,session:AsyncSession):
        addr_dump = addr.model_dump()
        try:
            address = Address(**addr_dump)
            session.add(address)
            await session.commit()
            await session.refresh(address)
            return address
        except SQLAlchemyError as e:
            await session.rollback()
            # Surface the real database error instead of returning None.
            raise HTTPException(status_code=500, detail=str(getattr(e, "orig", None) or e))
        

    async def get_all_addresses(self,session:AsyncSession):
        try:
            stmt = select(Address)
            result = await session.exec(stmt)
            return result.all()
        except SQLAlchemyError as e:
            await session.rollback()
            # Surface the real database error instead of returning None.
            raise HTTPException(status_code=500, detail=str(getattr(e, "orig", None) or e))

    async def update_address(self,addr_id:str,
                             addr:AddressUpdateSchema,
                             session:AsyncSession):
        row = await self.check_if_addr_exists(addr_id,session)
        if not row:
            raise HTTPException(status_code=404,detail="Address not found")
        update_data = addr.model_dump(exclude_unset=True)
        row.sqlmodel_update(update_data)
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row
        
        
