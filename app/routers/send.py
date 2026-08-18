from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.database import SessionLocal
from app.models import TelegramAccount
from app.account_manager import manager

router = APIRouter(
    prefix="/send",
    tags=["Messages"]
)


class SendMessageRequest(BaseModel):
    account_id: int
    target: str
    message: str


@router.post("/message")
async def send_message(data: SendMessageRequest):

    db = SessionLocal()

    try:

        # البحث عن الحساب
        account = db.query(TelegramAccount).filter(
            TelegramAccount.id == data.account_id
        ).first()

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        # لازم الحساب يكون Connected
        if account.status != "Connected":
            raise HTTPException(
                status_code=400,
                detail="Account is not connected"
            )

        # الحصول على Telegram Client
        client = await manager.connect(
            account.phone,
            account.session_name
        )

        # التأكد من تسجيل الدخول
        if not await client.is_user_authorized():

            account.status = "Disconnected"
            db.commit()

            raise HTTPException(
                status_code=401,
                detail="Telegram account is not authorized"
            )

        # التحقق من البيانات
        target = data.target.strip()
        message = data.message.strip()

        if not target:
            raise HTTPException(
                status_code=400,
                detail="Target is required"
            )

        if not message:
            raise HTTPException(
                status_code=400,
                detail="Message is required"
            )

        # إرسال الرسالة
        sent_message = await client.send_message(
            target,
            message
        )

        return {
            "success": True,
            "message": "Message sent successfully",
            "message_id": sent_message.id,
            "target": target
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to send message: {str(e)}"
        )

    finally:

        db.close()