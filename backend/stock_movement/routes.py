from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..config.database import get_db
from .schemas import StockMovementCreate, StockMovementResponse
from .services import apply_movement, list_movements as get_movements

router = APIRouter(prefix="/stock-movements", tags=["Stock Movements"])


@router.post("", response_model=StockMovementResponse)
def create_movement(
    payload: StockMovementCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return apply_movement(
        db,
        current.id,
        payload.product_id,
        payload.movement_type,
        payload.quantity,
        payload.note,
    )


@router.get("", response_model=list[StockMovementResponse])
def list_movements(
    product_id: int | None = None,
    movement_type: str | None = Query(default=None, pattern="^(IN|OUT|ADJUST)?$"),
    date: datetime | None = None,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    movement_date = date.date() if date else None
    return get_movements(db, current.id, product_id, movement_type, movement_date)
