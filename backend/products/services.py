from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..categories.models import Category
from .models import Product
from .schemas import ProductCreate, ProductUpdate
from ..suppliers.models import Supplier


def list_products(
    db: Session,
    user_id: int,
    search: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
) -> list[Product]:
    query = db.query(Product).filter(Product.user_id == user_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(Product.name.ilike(pattern) | Product.sku.ilike(pattern))
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    if supplier_id is not None:
        query = query.filter(Product.supplier_id == supplier_id)
    return query.order_by(Product.name).all()


def list_low_stock(db: Session, user_id: int) -> list[Product]:
    return (
        db.query(Product)
        .filter(
            Product.user_id == user_id,
            Product.quantity <= Product.reorder_level,
        )
        .order_by(Product.quantity)
        .all()
    )


def get_product(db: Session, user_id: int, product_id: int) -> Product:
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .first()
    )
    if not product:
        raise HTTPException(404, "Product not found")
    return product


def validate_category_supplier(
    db: Session, user_id: int, category_id: int, supplier_id: int
) -> None:
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == user_id)
        .first()
    )
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.user_id == user_id)
        .first()
    )
    if not category:
        raise HTTPException(404, "Category not found")
    if not supplier:
        raise HTTPException(404, "Supplier not found")


def create_product(db: Session, user_id: int, payload: ProductCreate) -> Product:
    validate_category_supplier(db, user_id, payload.category_id, payload.supplier_id)
    sku = payload.sku.strip()
    duplicate = (
        db.query(Product).filter(Product.user_id == user_id, Product.sku == sku).first()
    )
    if duplicate:
        raise HTTPException(409, "SKU already exists")

    product = Product(
        name=payload.name.strip(),
        sku=sku,
        selling_price=payload.selling_price,
        cost_price=payload.cost_price,
        quantity=0,
        reorder_level=payload.reorder_level,
        category_id=payload.category_id,
        supplier_id=payload.supplier_id,
        user_id=user_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(
    db: Session, user_id: int, product_id: int, payload: ProductUpdate
) -> Product:
    product = get_product(db, user_id, product_id)
    validate_category_supplier(db, user_id, payload.category_id, payload.supplier_id)
    sku = payload.sku.strip()
    duplicate = (
        db.query(Product)
        .filter(
            Product.user_id == user_id,
            Product.sku == sku,
            Product.id != product_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(409, "SKU already exists")

    for field in ("name", "sku"):
        setattr(product, field, getattr(payload, field).strip())
    product.selling_price = payload.selling_price
    product.cost_price = payload.cost_price
    product.reorder_level = payload.reorder_level
    product.category_id = payload.category_id
    product.supplier_id = payload.supplier_id
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, user_id: int, product_id: int) -> dict[str, str]:
    product = get_product(db, user_id, product_id)
    if product.movements:
        raise HTTPException(400, "Product with stock history cannot be deleted")
    db.delete(product)
    db.commit()
    return {"detail": "Product deleted"}
