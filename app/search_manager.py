from app.account_manager import manager
from app.database import SessionLocal
from app.models import TelegramGroup


# =====================================================
# SEARCH GROUPS / CHAT NAMES
# =====================================================

async def search_groups(
    session_name: str,
    keyword: str
):

    session_name = session_name.strip()
    keyword = keyword.strip()

    if not session_name:
        return {
            "status": "Failed",
            "message": "Session name is required"
        }

    if not keyword:
        return {
            "status": "Failed",
            "message": "Search keyword is required"
        }

    # Get client from manager
    client = manager.clients.get(session_name)

    # Try to reconnect if client is not in memory
    if client is None:

        try:

            client = await manager.connect(
                "",
                session_name
            )

        except Exception as e:

            print(
                "GROUP SEARCH CONNECT ERROR:",
                repr(e)
            )

            return {
                "status": "Failed",
                "message": f"Could not connect account: {str(e)}"
            }

    db = SessionLocal()
    results = []

    try:

        # Make sure Telegram is connected
        if not client.is_connected():
            await client.connect()

        # Make sure session is authorized
        if not await client.is_user_authorized():

            return {
                "status": "Failed",
                "message": "Telegram account is not authorized"
            }

        # Search inside dialogs
        async for dialog in client.iter_dialogs():

            title = dialog.name or ""

            if keyword.lower() in title.lower():

                entity = dialog.entity

                username = getattr(
                    entity,
                    "username",
                    None
                )

                link = None

                if username:
                    link = f"https://t.me/{username}"

                # Avoid duplicate records
                existing = db.query(
                    TelegramGroup
                ).filter(
                    TelegramGroup.name == title,
                    TelegramGroup.username == username
                ).first()

                if not existing:

                    group = TelegramGroup(
                        name=title,
                        username=username,
                        link=link
                    )

                    db.add(group)
                    db.commit()

                results.append({
                    "name": title,
                    "username": username,
                    "link": link
                })

        return {
            "status": "Success",
            "count": len(results),
            "groups": results
        }

    except Exception as e:

        db.rollback()

        print(
            "GROUP SEARCH ERROR:",
            repr(e)
        )

        return {
            "status": "Failed",
            "message": repr(e)
        }

    finally:

        db.close()


# =====================================================
# SEARCH INSIDE TELEGRAM MESSAGES
# =====================================================

async def search_messages(
    session_name: str,
    chat: str,
    keyword: str,
    limit: int = 100
):

    session_name = session_name.strip()
    chat = chat.strip()
    keyword = keyword.strip()

    # -------------------------------------------------
    # Validate input
    # -------------------------------------------------

    if not session_name:

        return {
            "success": False,
            "status": "Failed",
            "message": "Session name is required"
        }

    if not chat:

        return {
            "success": False,
            "status": "Failed",
            "message": "Chat username or ID is required"
        }

    if not keyword:
        return {
            "success": False,
            "status": "Failed",
            "message": "Search keyword is required"
        }

    # -------------------------------------------------
    # Get Telegram client
    # -------------------------------------------------

    client = manager.clients.get(session_name)

    # Client not currently in memory
    # Try reconnecting automatically
    if client is None:

        try:

            client = await manager.connect(
                "",
                session_name
            )

        except Exception as e:

            print(
                "MESSAGE SEARCH CONNECT ERROR:",
                repr(e)
            )

            return {
                "success": False,
                "status": "Failed",
                "message": (
                    f"Could not connect account: {str(e)}"
                )
            }

    results = []

    try:

        # -------------------------------------------------
        # Check connection
        # -------------------------------------------------

        if not client.is_connected():

            await client.connect()

        # -------------------------------------------------
        # Check authorization
        # -------------------------------------------------

        if not await client.is_user_authorized():

            return {
                "success": False,
                "status": "Failed",
                "message": (
                    "Telegram account is not authorized"
                )
            }

        # -------------------------------------------------
        # Get target chat
        # -------------------------------------------------

        entity = await client.get_entity(chat)

        # -------------------------------------------------
        # Search messages
        # -------------------------------------------------

        async for message in client.iter_messages(
            entity,
            search=keyword,
            limit=limit
        ):

            # Ignore empty messages
            if not message.message:
                continue

            # -------------------------------------------------
            # Get sender
            # -------------------------------------------------

            sender_name = None

            try:

                sender = await message.get_sender()

                if sender:

                    sender_name = (
                        getattr(
                            sender,
                            "first_name",
                            None
                        )
                        or getattr(
                            sender,
                            "title",
                            None
                        )
                        or getattr(
                            sender,
                            "username",
                            None
                        )
                    )

            except Exception as sender_error:

                print(
                    "SENDER ERROR:",
                    repr(sender_error)
                )

                sender_name = None

            # -------------------------------------------------
            # Build message link
            # -------------------------------------------------

            message_link = None

            username = getattr(
                entity,
                "username",
                None
            )

            if username and message.id:

                message_link = (
                    f"https://t.me/"
                    f"{username}/"
                    f"{message.id}"
                )

            # -------------------------------------------------
            # Add result
            # -------------------------------------------------

            results.append({

                "message_id": message.id,

                "text": message.message,

                "sender": sender_name,
                "date": (
                    message.date.isoformat()
                    if message.date
                    else None
                ),

                "link": message_link

            })

        # -------------------------------------------------
        # Successful search
        # -------------------------------------------------

        return {

            "success": True,

            "status": "Success",

            "chat": chat,

            "keyword": keyword,

            "count": len(results),

            "results": results

        }

    except Exception as e:

        print(
            "MESSAGE SEARCH ERROR:",
            repr(e)
        )

        return {

            "success": False,

            "status": "Failed",

            "message": repr(e)

        }