from telethon.errors import FloodWaitError
from app.account_manager import manager


async def send_to_groups(session_name, groups, message):

    if session_name not in manager.clients:
        return {
            "status": "Failed",
            "message": "Account not connected"
        }

    client = manager.clients[session_name]

    results = []

    for group in groups:

        try:

            await client.send_message(
                entity=group,
                message=message
            )

            results.append({
                "group": group,
                "status": "Success"
            })

        except FloodWaitError as e:

            results.append({
                "group": group,
                "status": "FloodWait",
                "wait": e.seconds
            })

        except Exception as e:

            results.append({
                "group": group,
                "status": "Failed",
                "error": str(e)
            })

    return results