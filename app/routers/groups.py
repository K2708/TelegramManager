from fastapi import APIRouter
from app.database import SessionLocal
from app.models import TelegramGroup


router = APIRouter(
    prefix="/groups",
    tags=["Groups"]
)


@router.get("/")
def get_groups():

    db = SessionLocal()

    groups = db.query(TelegramGroup).all()

    db.close()

    return groups