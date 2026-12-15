from datetime import date, datetime, time, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..products.models import Product
from .models import Sale
from ..stock_movement.models import StockMovement


def list_sales(
    db: Session,
    user_id: int,
    product_id: int | None = None,
    sale_date: date | None = None,
) -> list[Sale]:
    query = db.query(Sale).filter(Sale.user_id == user_id)
    if product_id is not None:
        query = query.filter(Sale.product_id == product_id)
    if sale_date is not None:
        start = datetime.combine(sale_date, time.min)
        query = query.filter(
            Sale.created_at >= start,
            Sale.created_at < start + timedelta(days=1),
        )
    return query.order_by(Sale.created_at.desc()).all()


def create_sale(db: Session, user_id: int, product_id: int, quantity: int) -> Sale:
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .with_for_update()
        .first()
    )
    if not product:
        raise HTTPException(404, "Product not found")
    if quantity <= 0:
        raise HTTPException(400, "Quantity must be greater than zero")
    if product.quantity < quantity:
        raise HTTPException(400, "Insufficient stock")

    sale = Sale(
        product_id=product.id,
        user_id=user_id,
        quantity=quantity,
        unit_price=product.selling_price,
        cost_price=product.cost_price,
        total=round(product.selling_price * quantity, 2),
    )
    product.quantity -= quantity
    movement = StockMovement(
        product_id=product.id,
        user_id=user_id,
        movement_type="OUT",
        quantity=-quantity,
        note="Sale",
        stock_after=product.quantity,
    )
    db.add(sale)
    db.add(movement)
    db.commit()
    db.refresh(sale)
    return sale
