from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from .models import Purchases
from .schemas import PurchaseCreateSchema,PurchaseUpdateSchema
from sqlmodel import select,desc
from datetime import date
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.dialects.postgresql import insert
from enum import Enum
from sqlalchemy import Date
from fastapi import HTTPException
from src.inventory.service import InventoryService
from src.inventory.models import Inventory
from sqlalchemy import func


class PurchaseService:

    def __init__(self):
         self.inv_service = InventoryService()

    async def purchase_save(self,
                              pur_data:PurchaseCreateSchema,
                              session:AsyncSession):
            """
            Save the purchase and add its quantity to inventory, in one transaction.
            - inv_id given: that inventory item's stock goes up (404 if it does not exist);
              the purchase takes the item's name and metric.
            - no inv_id: an inventory item with the same name (case-insensitive) and metric
              is restocked if there is one, otherwise a new inventory item is created.
            """
            pur_dump = pur_data.model_dump(exclude={"inv_id"})
            if pur_dump['quantity'] <= 0:
                raise HTTPException(status_code=422, detail='Quantity must be greater than 0')
            try:
                inv = None
                if pur_data.inv_id:
                    inv = await session.get(Inventory, pur_data.inv_id)
                    if not inv:
                        raise HTTPException(status_code=404, detail='Inventory item not found')
                    pur_dump['name'] = inv.name
                    pur_dump['metric'] = inv.metric
                else:
                    stmt = select(Inventory).where(
                        func.lower(func.trim(Inventory.name)) == pur_dump['name'].strip().lower(),
                        Inventory.metric == pur_dump['metric'],
                    ).limit(1)
                    inv = (await session.exec(stmt)).first()

                if inv:
                    inv.avl_qty = (inv.avl_qty or 0) + pur_dump['quantity']
                    inv.last_updated_date = func.now()
                else:
                    inv = Inventory(name=pur_dump['name'].strip(), metric=pur_dump['metric'], avl_qty=pur_dump['quantity'])
                session.add(inv)

                purchase = Purchases(**pur_dump)
                session.add(purchase)
                await session.commit()
                await session.refresh(purchase)
                return purchase
            except HTTPException:
                await session.rollback()
                raise
            except SQLAlchemyError as e:
                await session.rollback()
                raise HTTPException(status_code=500, detail=str(e.orig) if hasattr(e, "orig") else str(e))


    async def update_purchase(self,
                              pur_id:str,
                              pur_data:PurchaseUpdateSchema,
                              session:AsyncSession):
         """
         Patch the items needed to update the purchased item
         """
         db_pur = await session.get(Purchases,pur_id)
         if not db_pur:
              raise HTTPException(status_code=404,detail='Purchase Item not found')
         pur_data = pur_data.model_dump(exclude_unset=True)
         db_pur.sqlmodel_update(pur_data)
         session.add(db_pur)
         await session.commit()
         await session.refresh(db_pur)
         return db_pur

    async def get_purchases_between_dates(self,
                                          from_date:date,
                                          to_date:date,
                                          session:AsyncSession):
         stmt = select(Purchases).where(Purchases.purchased_on.between(from_date,to_date))
         data= await session.exec(stmt)
         result = data.all()
         return result


    async def get_latest_purchases(self,
                                              session:AsyncSession):
             stmt = select(Purchases).order_by(desc(Purchases.purchased_on)).limit(10)
             data= await session.exec(stmt)
             result = data.all()
             return result