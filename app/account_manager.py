from app.telegram_client import get_client


class AccountManager:

    def __init__(self):
        self.clients = {}

    async def connect(self, phone, session_name):

        # إذا كان الحساب متصل بالفعل
        if session_name in self.clients:

            client = self.clients[session_name]

            if client.is_connected():
                return client

            del self.clients[session_name]

        # إنشاء Telegram client
        client = get_client(session_name)

        # الاتصال
        if not client.is_connected():
            await client.connect()

        # حفظ العميل
        self.clients[session_name] = client

        return client

    async def disconnect(self, session_name):

        client = self.clients.get(session_name)

        if not client:
            return False

        try:

            if client.is_connected():
                await client.disconnect()

        finally:

            self.clients.pop(session_name, None)

        return True

    def get_status(self):

        total = len(self.clients)

        return {
            "connected": total,
            "max": 50,
            "available": max(0, 50 - total)
        }

    def get_clients(self):

        return list(self.clients.keys())

    def get_running_accounts(self):

        return list(self.clients.keys())

    async def disconnect_all(self):

        for session_name in list(self.clients.keys()):

            await self.disconnect(session_name)


manager = AccountManager()