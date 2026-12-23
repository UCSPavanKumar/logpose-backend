from sqlalchemy.ext.asyncio.session import AsyncSession
from src.orders.models import Orders,OrderItems
from src.menu.models import Menu
from src.address.models import Address
from sqlmodel import select,asc,desc
from sqlalchemy import func, String, cast

class DashboardService:
    async def flat_wise_orders(self,session:AsyncSession):
        """
        Per flat: no_of_orders = number of items ordered (sum of quantities),
        total_amount = sum of price x quantity. Highest amount first.
        """
        statement = (
            select(func.concat(Address.tower,"-",cast(Address.floor,String),"-",cast(Address.house_no,String)).label("flat"),
                   func.sum(OrderItems.quantity).label("no_of_orders"),
                   func.sum(Menu.price*OrderItems.quantity).label("total_amount"))
            .select_from(Orders)
            .join(Address,Address.addr_id==Orders.flat)
            .join(OrderItems,OrderItems.order_id==Orders.order_id)
            .join(Menu,Menu.id==OrderItems.menu_id)
            .group_by(Address.addr_id,Address.tower,Address.floor,Address.house_no)
            .order_by(desc("total_amount"))
        )
        result = await session.exec(statement)
        return result.all()

    async def day_wise_orders(self,session:AsyncSession):
        """
        Per order date: no_of_orders = distinct orders that day,
        total_amount = sum of price x quantity. Oldest date first.
        """
        statement = (
            select(Orders.order_dt.label("order_date"),
                   func.count(func.distinct(Orders.order_id)).label("no_of_orders"),
                   func.sum(Menu.price*OrderItems.quantity).label("total_amount"))
            .join(OrderItems,OrderItems.order_id==Orders.order_id)
            .join(Menu,Menu.id==OrderItems.menu_id)
            .group_by(Orders.order_dt)
            .order_by(asc(Orders.order_dt))
        )
        result = await session.exec(statement)
        return result.all()

    async def order_wise_operating_profit(self,session:AsyncSession):
        """
        Calculate sales - Food cost - Operating Expenses to arrive at per order profit
        """
        pass

    async def item_wise_count(self,session:AsyncSession):
        statement = (
                    select(Menu.name.label("recipe_name"),
                           func.sum(OrderItems.quantity).label("no_of_orders"),  # portions, not order lines
                           func.sum(Menu.price*OrderItems.quantity).label("amount"))
                    .join(Menu,Menu.id==OrderItems.menu_id)
                    .group_by(Menu.name)
                )
        result = await session.exec(statement)
        return result.all()

