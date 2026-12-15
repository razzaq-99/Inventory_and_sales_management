from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..config.database import get_db
from .schemas import DashboardResponse
from .services import dashboard

router = APIRouter(prefix="/reports", tags=["Dashboard"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db), current: User = Depends(get_current_user)
):
    return dashboard(db, current.id)
