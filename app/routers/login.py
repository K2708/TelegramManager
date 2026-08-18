from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.utils.logger import save_log

from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError,
    FloodWaitError,
    PhoneNumberInvalidError,
)

from app.database import SessionLocal
from app.models import TelegramAccount
from app.account_manager import manager


router = APIRouter(
    prefix="/login",
    tags=["Login"]
)


# =========================================================
# Request Models
# =========================================================

class CodeRequest(BaseModel):
    code: str


class PasswordRequest(BaseModel):
    password: str


# =========================================================
# Temporary Login Data
# =========================================================

pending_logins = {}


# =========================================================
# START LOGIN
# =========================================================

@router.post("/start/{account_id}")
async def start_login(account_id: int):

    db = SessionLocal()

    try:

        account = (
            db.query(TelegramAccount)
            .filter(TelegramAccount.id == account_id)
            .first()
        )

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        phone = account.phone
        session_name = account.session_name

        # Connect Telegram client
        client = await manager.connect(
            phone,
            session_name
        )

        # Check existing authorization
        if await client.is_user_authorized():

            account.status = "Connected"
            db.commit()

            me = await client.get_me()

            return {
                "success": True,
                "status": "connected",
                "message": "Account is already connected",
                "name": me.first_name,
                "username": me.username
            }

        # Send Telegram verification code
        try:

            sent = await client.send_code_request(phone)

        except PhoneNumberInvalidError:

            raise HTTPException(
                status_code=400,
                detail="Invalid phone number."
            )

        # Store temporary login information
        pending_logins[account_id] = {
            "phone": phone,
            "session_name": session_name,
            "phone_code_hash": sent.phone_code_hash
        }

        account.status = "Waiting for Code"
        db.commit()

        return {
            "success": True,
            "status": "code_required",
            "message": "Telegram login code sent successfully."
        }

    except FloodWaitError as e:

        raise HTTPException(
            status_code=429,
            detail=f"Telegram requires waiting {e.seconds} seconds before requesting another code."
        )

    finally:

        db.close()


# =========================================================
# VERIFY CODE
# =========================================================

@router.post("/code/{account_id}")
async def verify_code(
    account_id: int,
    request: CodeRequest
):

    login_data = pending_logins.get(account_id)

    if not login_data:
        raise HTTPException(
            status_code=400,
            detail="Login session expired. Click Connect again."
        )

    db = SessionLocal()

    try:

        account = (
            db.query(TelegramAccount)
            .filter(TelegramAccount.id == account_id)
            .first()
        )

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        client = await manager.connect(
            login_data["phone"],
            login_data["session_name"]
        )

        try:

            await client.sign_in(
                phone=login_data["phone"],
                code=request.code,
                phone_code_hash=login_data["phone_code_hash"]
            )

        except SessionPasswordNeededError:

            account.status = "2FA Required"
            db.commit()

            return {
                "success": True,
                "status": "password_required",
                "message": "Two-factor authentication password required."
            }

        except PhoneCodeInvalidError:

            raise HTTPException(
                status_code=400,
                detail="Invalid Telegram verification code."
            )

        except PhoneCodeExpiredError:

            pending_logins.pop(account_id, None)

            account.status = "Disconnected"
            db.commit()

            raise HTTPException(
                status_code=400,
                detail="Telegram verification code expired. Click Connect to request a new code."
            )

        account.status = "Connected"
        db.commit()

        pending_logins.pop(account_id, None)

        me = await client.get_me()

        return {
            "success": True,
            "status": "connected",
            "message": "Account connected successfully.",
            "name": me.first_name,
            "username": me.username
        }

    finally:

        db.close()

# =========================================================
# VERIFY 2FA PASSWORD
# =========================================================

@router.post("/password/{account_id}")
async def verify_password(
    account_id: int,
    request: PasswordRequest
):

    login_data = pending_logins.get(account_id)

    if not login_data:

        raise HTTPException(
            status_code=400,
            detail="Login session expired. Click Connect again."
        )

    db = SessionLocal()

    try:

        account = (
            db.query(TelegramAccount)
            .filter(TelegramAccount.id == account_id)
            .first()
        )

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        client = await manager.connect(
            login_data["phone"],
            login_data["session_name"]
        )

        try:

            await client.sign_in(
                password=request.password
            )

        except Exception as e:

            raise HTTPException(
                status_code=400,
                detail=f"2FA login failed: {str(e)}"
            )

        account.status = "Connected"
        db.commit()

        pending_logins.pop(account_id, None)

        me = await client.get_me()

        return {
            "success": True,
            "status": "connected",
            "message": "Account connected successfully.",
            "name": me.first_name,
            "username": me.username
        }

    finally:

        db.close()