from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..config.database import get_db
from .schemas import SupplierCreate, SupplierResponse, SupplierUpdate
from .services import create_supplier, delete_supplier, list_suppliers, update_supplier

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


@router.get("", response_model=list[SupplierResponse])
def get_suppliers(
    db: Session = Depends(get_db), current: User = Depends(get_current_user)
):
    return list_suppliers(db, current.id)


@router.post("", response_model=SupplierResponse)
def add_supplier(
    payload: SupplierCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return create_supplier(db, current.id, payload)


@router.put("/{supplier_id}", response_model=SupplierResponse)
def edit_supplier(
    supplier_id: int,
    payload: SupplierUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return update_supplier(db, current.id, supplier_id, payload)


@router.delete("/{supplier_id}")
def remove_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return delete_supplier(db, current.id, supplier_id)
