from fastapi import APIRouter
from app.join_manager import join_group

router = APIRouter(
    prefix="/join",
    tags=["Auto Join"]
)

@router.post("/")
async def auto_join(session_name: str, group: str):
    return await join_group(session_name, group)