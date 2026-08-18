from app.telegram_client import get_client


async def connect(session_name: str):
    client = get_client(session_name)

    if not client.is_connected():
        await client.connect()

    return client


async def disconnect(session_name: str):
    client = get_client(session_name)

    if client.is_connected():
        await client.disconnect()


async def get_me(session_name: str):
    client = await connect(session_name)

    me = await client.get_me()

    return me