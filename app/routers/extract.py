from fastapi import APIRouter

from app.account_manager import manager
from app.link_extractor import extract_links
from app.database import SessionLocal
from app.models import TelegramAccount


router = APIRouter(
    prefix="/extract",
    tags=["Extract Links"]
)


@router.get("/")
async def extract(
    session_name: str,
    group: str,
    limit: int = 1000
):

    session_name = session_name.strip()
    group = group.strip()

    if not session_name:
        return {
            "success": False,
            "status": "Failed",
            "message": "Session name is required"
        }

    if not group:
        return {
            "success": False,
            "status": "Failed",
            "message": "Group is required"
        }

    db = SessionLocal()

    try:

        # =====================================================
        # 1. Check if client already exists in memory
        # =====================================================

        client = manager.clients.get(session_name)

        # =====================================================
        # 2. If not connected, get account from database
        #    and reconnect it
        # =====================================================

        if client is None:

            account = db.query(TelegramAccount).filter(
                TelegramAccount.session_name == session_name
            ).first()

            if not account:

                return {
                    "success": False,
                    "status": "Failed",
                    "message": "Account not found",
                    "requested_session": session_name,
                    "connected_sessions": manager.get_clients()
                }

            try:

                client = await manager.connect(
                    account.phone,
                    account.session_name
                )

            except Exception as e:

                print("EXTRACT RECONNECT ERROR:", repr(e))

                return {
                    "success": False,
                    "status": "Failed",
                    "message": f"Could not connect account: {str(e)}",
                    "requested_session": session_name,
                    "connected_sessions": manager.get_clients()
                }

        # =====================================================
        # 3. Make sure Telegram connection is active
        # =====================================================

        if not client.is_connected():

            await client.connect()

        # =====================================================
        # 4. Check Telegram authorization
        # =====================================================

        if not await client.is_user_authorized():

            return {
                "success": False,
                "status": "Failed",
                "message": "Telegram account is not authorized",
                "requested_session": session_name
            }

        # =====================================================
        # 5. Extract Telegram + WhatsApp links
        # =====================================================

        result = await extract_links(
            client,
            group,
            limit
        )

        # =====================================================
        # 6. Return result
        # =====================================================

        return {
            "success": True,
            "status": "Success",
            "group": group,
            "result": result
        }

    except Exception as e:

        print("EXTRACT ERROR:", repr(e))

        return {
            "success": False,
            "status": "Failed",
            "message": str(e)
        }

    finally:

        db.close()