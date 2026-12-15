from fastapi import HTTPException
from sqlalchemy.orm import Session

from .models import Supplier
from .schemas import SupplierCreate, SupplierUpdate


def list_suppliers(db: Session, user_id: int) -> list[Supplier]:
    return (
        db.query(Supplier)
        .filter(Supplier.user_id == user_id)
        .order_by(Supplier.name)
        .all()
    )


def get_supplier(db: Session, user_id: int, supplier_id: int) -> Supplier:
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.user_id == user_id)
        .first()
    )
    if not supplier:
        raise HTTPException(404, "Supplier not found")
    return supplier


def create_supplier(db: Session, user_id: int, payload: SupplierCreate) -> Supplier:
    data = payload.model_dump()
    data["name"] = data["name"].strip()
    data["phone"] = data["phone"].strip()
    data["email"] = data["email"].lower()
    data["address"] = data["address"].strip()
    supplier = Supplier(**data, user_id=user_id)
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


def update_supplier(
    db: Session, user_id: int, supplier_id: int, payload: SupplierUpdate
) -> Supplier:
    supplier = get_supplier(db, user_id, supplier_id)
    for field, value in payload.model_dump().items():
        setattr(
            supplier,
            field,
            value.strip().lower() if field == "email" else value.strip(),
        )
    db.commit()
    db.refresh(supplier)
    return supplier


def delete_supplier(db: Session, user_id: int, supplier_id: int) -> dict[str, str]:
    supplier = get_supplier(db, user_id, supplier_id)
    if supplier.products:
        raise HTTPException(400, "Supplier cannot be deleted because it has products")
    db.delete(supplier)
    db.commit()
    return {"detail": "Supplier deleted"}
