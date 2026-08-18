from fastapi import APIRouter
from app.search_manager import (
    search_groups,
    search_messages
)


router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.get("/")
async def search(
    session_name: str,
    keyword: str
):

    results = await search_groups(
        session_name,
        keyword
    )

    return {
        "keyword": keyword,
        "results": results
    }


@router.get("/messages")
async def search_chat_messages(
    session_name: str,
    chat: str,
    keyword: str,
    limit: int = 100
):

    return await search_messages(
        session_name=session_name,
        chat=chat,
        keyword=keyword,
        limit=limit
    )