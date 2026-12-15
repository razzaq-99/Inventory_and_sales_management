from datetime import date, datetime, time, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..products.models import Product
from .models import StockMovement


def list_movements(
    db: Session,
    user_id: int,
    product_id: int | None = None,
    movement_type: str | None = None,
    movement_date: date | None = None,
) -> list[StockMovement]:
    query = db.query(StockMovement).filter(StockMovement.user_id == user_id)
    if product_id is not None:
        query = query.filter(StockMovement.product_id == product_id)
    if movement_type:
        query = query.filter(StockMovement.movement_type == movement_type)
    if movement_date is not None:
        start = datetime.combine(movement_date, time.min)
        query = query.filter(
            StockMovement.created_at >= start,
            StockMovement.created_at < start + timedelta(days=1),
        )
    return query.order_by(StockMovement.created_at.desc()).all()


def apply_movement(
    db: Session,
    user_id: int,
    product_id: int,
    movement_type: str,
    quantity: int,
    note: str,
) -> StockMovement:
    if movement_type not in {"IN", "OUT", "ADJUST"}:
        raise HTTPException(400, "Invalid stock movement type")
    if not note.strip():
        raise HTTPException(400, "Movement reason is required")
    if movement_type in ("IN", "OUT") and quantity <= 0:
        raise HTTPException(400, "IN and OUT quantity must be greater than zero")
    if movement_type == "ADJUST" and quantity == 0:
        raise HTTPException(400, "ADJUST quantity cannot be zero")

    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .with_for_update()
        .first()
    )
    if not product:
        raise HTTPException(404, "Product not found")

    if movement_type == "IN":
        new_quantity = product.quantity + quantity
        recorded_quantity = quantity
    elif movement_type == "OUT":
        new_quantity = product.quantity - quantity
        recorded_quantity = -quantity
        if new_quantity < 0:
            raise HTTPException(400, "Insufficient stock")
    else:
        new_quantity = product.quantity + quantity
        recorded_quantity = quantity
        if new_quantity < 0:
            raise HTTPException(400, "Stock cannot go below zero")

    product.quantity = new_quantity
    movement = StockMovement(
        product_id=product.id,
        user_id=user_id,
        movement_type=movement_type,
        quantity=recorded_quantity,
        note=note.strip(),
        stock_after=new_quantity,
    )
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement
