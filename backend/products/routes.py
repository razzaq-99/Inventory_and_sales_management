from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..config.database import get_db
from .schemas import ProductCreate, ProductResponse, ProductUpdate
from .services import (
    create_product,
    delete_product,
    list_low_stock,
    list_products as get_products,
    update_product,
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=list[ProductResponse])
def list_products(
    search: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return get_products(db, current.id, search, category_id, supplier_id)


@router.get("/low-stock", response_model=list[ProductResponse])
def low_stock(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    return list_low_stock(db, current.id)


@router.post("", response_model=ProductResponse)
def add_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return create_product(db, current.id, payload)


@router.put("/{product_id}", response_model=ProductResponse)
def edit_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return update_product(db, current.id, product_id, payload)


@router.delete("/{product_id}")
def remove_product(
    product_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return delete_product(db, current.id, product_id)
