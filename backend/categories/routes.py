from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from .schemas import CategoryCreate, CategoryResponse, CategoryUpdate
from .services import create_category, delete_category, list_categories, update_category
from ..config.database import get_db

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db), current: User = Depends(get_current_user)
):
    return list_categories(db, current.id)


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def add_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return create_category(db, current.id, payload)


@router.put("/{category_id}", response_model=CategoryResponse)
def edit_category(
    category_id: int,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return update_category(db, current.id, category_id, payload)


@router.delete("/{category_id}")
def remove_category(
    category_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    return delete_category(db, current.id, category_id)
