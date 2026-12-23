from fastapi import FastAPI,status,Request
from starlette.responses import HTMLResponse, JSONResponse

from src.db.main import init_db

from src.menu.routes import menu_router
from src.inventory.routes import inv_router
from src.address.routes import addr_router
from src.purchases.routes import pur_router
from src.recipe.routes import recipe_router
from src.orders.routes import order_router
from src.dashboard.routes import dash_router
from src.auth.routes import auth_router
from src.payments.routes import pay_router
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

VERSION = 'v1'

@asynccontextmanager
async def lifespan(app:FastAPI):
    print('Server Starting...')
    await init_db()
    yield
    print('Server Stopped..')

app = FastAPI(
    title='Log Pose Backend',
    version=VERSION,
    description='REST API Service'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(inv_router,prefix=f'/api/{VERSION}/inventory')
app.include_router(menu_router,prefix=f'/api/{VERSION}/menu')
app.include_router(pur_router,prefix=f'/api/{VERSION}/purchases')
app.include_router(addr_router,prefix=f'/api/{VERSION}/address')
app.include_router(recipe_router,prefix=f'/api/{VERSION}/recipe')
app.include_router(order_router,prefix=f'/api/{VERSION}/orders')
app.include_router(dash_router,prefix=f'/api/{VERSION}/dash')
app.include_router(auth_router,prefix=f'/api/{VERSION}/auth',tags=['auth'])
app.include_router(pay_router,prefix=f'/api/{VERSION}/payments',tags=['payments'])

@app.get("/", response_class=JSONResponse)
async def index(request: Request):
    return {"message": "Inside API"}



