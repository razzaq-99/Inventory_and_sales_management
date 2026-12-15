from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..config.database import get_db
from .schemas import SaleCreate, SaleResponse
from .services import create_sale, list_sales as get_sales

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("", response_model=SaleResponse)
def record_sale(
    payload: SaleCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return create_sale(db, current.id, payload.product_id, payload.quantity)


@router.get("", response_model=list[SaleResponse])
def list_sales(
    product_id: int | None = None,
    date: datetime | None = None,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    sale_date = date.date() if date else None
    return get_sales(db, current.id, product_id, sale_date)
