from pathlib import Path
import os

from dotenv import load_dotenv
from telethon import TelegramClient


# تحميل متغيرات البيئة
load_dotenv()


# Telegram API credentials
API_ID_RAW = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")


if not API_ID_RAW:
    raise RuntimeError("API_ID is missing from .env")

if not API_HASH:
    raise RuntimeError("API_HASH is missing from .env")


try:
    API_ID = int(API_ID_RAW)
except ValueError:
    raise RuntimeError("API_ID must be a number")


# مجلد Sessions
SESSION_DIR = Path("sessions")
SESSION_DIR.mkdir(parents=True, exist_ok=True)


# العملاء الموجودون في الذاكرة
clients = {}


def get_client(session_name: str) -> TelegramClient:

    if not session_name:
        raise ValueError("Session name is required")

    # منع استخدام مسارات داخل اسم الـSession
    safe_name = Path(session_name).name

    if safe_name not in clients:

        session_path = SESSION_DIR / safe_name

        clients[safe_name] = TelegramClient(
            str(session_path),
            API_ID,
            API_HASH
        )

    return clients[safe_name]


async def connect_client(session_name: str):

    client = get_client(session_name)

    if not client.is_connected():
        await client.connect()

    return client


async def disconnect_client(session_name: str):

    safe_name = Path(session_name).name

    client = clients.get(safe_name)

    if not client:
        return False

    if client.is_connected():
        await client.disconnect()

    return True