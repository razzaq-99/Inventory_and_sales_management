from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .auth.models import User
from .categories.models import Category
from .suppliers.models import Supplier
from .products.models import Product
from .stock_movement.models import StockMovement
from .sales.models import Sale
from .config.database import Base, engine
from .auth.routes import router as auth_router
from .categories.routes import router as categories_router
from .suppliers.routes import router as suppliers_router
from .products.routes import router as products_router
from .stock_movement.routes import router as movements_router
from .sales.routes import router as sales_router
from .reports.routes import router as reports_router

app = FastAPI(title="Inventory and Sales Tracker", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(suppliers_router)
app.include_router(products_router)
app.include_router(movements_router)
app.include_router(sales_router)
app.include_router(reports_router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"name": "Inventory and Sales Tracker", "status": "running"}
