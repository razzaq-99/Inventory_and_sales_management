from fastapi import HTTPException
from sqlalchemy.orm import Session

from .models import Category
from .schemas import CategoryCreate, CategoryUpdate


def list_categories(db: Session, user_id: int) -> list[Category]:
    return (
        db.query(Category)
        .filter(Category.user_id == user_id)
        .order_by(Category.name)
        .all()
    )


def get_category(db: Session, user_id: int, category_id: int) -> Category:
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == user_id)
        .first()
    )
    if not category:
        raise HTTPException(404, "Category not found")
    return category


def create_category(db: Session, user_id: int, payload: CategoryCreate) -> Category:
    name = payload.name.strip()
    existing = (
        db.query(Category)
        .filter(Category.user_id == user_id, Category.name == name)
        .first()
    )
    if existing:
        raise HTTPException(409, "Category name already exists")

    category = Category(
        name=name, description=payload.description.strip(), user_id=user_id
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(
    db: Session, user_id: int, category_id: int, payload: CategoryUpdate
) -> Category:
    category = get_category(db, user_id, category_id)
    name = payload.name.strip()
    duplicate = (
        db.query(Category)
        .filter(
            Category.user_id == user_id,
            Category.name == name,
            Category.id != category_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(409, "Category name already exists")

    category.name = name
    category.description = payload.description.strip()
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, user_id: int, category_id: int) -> dict[str, str]:
    category = get_category(db, user_id, category_id)
    if category.products:
        raise HTTPException(400, "Category cannot be deleted because it has products")
    db.delete(category)
    db.commit()
    return {"detail": "Category deleted"}
