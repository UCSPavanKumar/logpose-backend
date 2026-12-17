from sqlmodel import create_engine,text,SQLModel
from sqlalchemy.ext.asyncio import AsyncEngine,create_async_engine,async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from src.config import Config

main_engine = create_async_engine(
    url = Config.DATABASE_URL,
    echo=True
)


async def init_db():
    async with main_engine.begin() as conn:
        from src.purchases.models import Purchases
        from src.address.models import Address
        from src.inventory.models import Inventory
        from src.menu.models import Menu
        from src.recipe.models import RecipeItems,Recipe
        from src.orders.models import Orders,OrderItems
        await conn.run_sync(Base.metadata.create_all)

       


async def get_session() -> AsyncSession:
    Session = async_sessionmaker(
        bind = main_engine,
        class_=AsyncSession,
        expire_on_commit=False

    )
    async with Session() as session:
        yield session

   



