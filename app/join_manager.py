from telethon.tl.functions.channels import JoinChannelRequest
from telethon.errors import (
    UserAlreadyParticipantError,
    FloodWaitError,
    InviteHashInvalidError,
    InviteHashExpiredError,
)

from app.account_manager import manager


async def join_group(session_name: str, group: str):

    # Get the client directly from AccountManager
    client = manager.clients.get(session_name)

    # If client is not in memory, try reconnecting it
    if client is None:

        try:
            client = await manager.connect(
                "",
                session_name
            )
        except Exception as e:

            return {
                "success": False,
                "status": "Failed",
                "message": f"Could not connect account: {str(e)}"
            }

    try:

        # Make sure Telegram connection is active
        if not client.is_connected():
            await client.connect()

        # Make sure the account is authorized
        if not await client.is_user_authorized():

            return {
                "success": False,
                "status": "Failed",
                "message": "Telegram account is not authorized"
            }

        # Clean target
        group = group.strip()

        if not group:
            return {
                "success": False,
                "status": "Failed",
                "message": "Group is required"
            }

        # Join public group/channel
        entity = await client.get_entity(group)

        await client(
            JoinChannelRequest(entity)
        )

        return {
            "success": True,
            "status": "Success",
            "message": f"Joined {group}"
        }

    except UserAlreadyParticipantError:

        return {
            "success": True,
            "status": "Already Joined",
            "message": f"Account is already a member of {group}"
        }

    except InviteHashInvalidError:

        return {
            "success": False,
            "status": "Failed",
            "message": "Invalid invite link"
        }

    except InviteHashExpiredError:

        return {
            "success": False,
            "status": "Failed",
            "message": "Invite link has expired"
        }

    except FloodWaitError as e:

        return {
            "success": False,
            "status": "Flood Wait",
            "message": f"Telegram requires waiting {e.seconds} seconds"
        }

    except Exception as e:

        print("AUTO JOIN ERROR:", repr(e))

        return {
            "success": False,
            "status": "Failed",
            "message": repr(e)
        }