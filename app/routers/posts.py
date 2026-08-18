from fastapi import APIRouter
from app.post_manager import send_post_multiple



router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)


@router.post("/send-multiple")
async def send_multiple_post(
    session_names: list[str],
    group: str,
    message: str
):

    result = await send_post_multiple(
        session_names,
        group,
        message
    )


    return {
        "results": result
    }