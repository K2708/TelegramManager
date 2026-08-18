import re
from telethon import TelegramClient

telegram_pattern = r"(https?://t\.me/[A-Za-z0-9_+/=?&%-]+)"
whatsapp_pattern = r"(https?://chat\.whatsapp\.com/[A-Za-zA-Z0-9]+)"


async def extract_links(client: TelegramClient, group, limit=1000):

    telegram_links = set()
    whatsapp_links = set()

    async for message in client.iter_messages(group, limit=limit):

        if not message.message:
            continue

        text = message.message

        telegram_links.update(
            re.findall(telegram_pattern, text)
        )

        whatsapp_links.update(
            re.findall(whatsapp_pattern, text)
        )

    return {
        "telegram_links": sorted(list(telegram_links)),
        "whatsapp_links": sorted(list(whatsapp_links))
    }