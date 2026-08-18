from fastapi import APIRouter
from app.database import SessionLocal
from app.models import TelegramAccount
from app.schemas import AccountCreate
from app.utils.logger import save_log
from app.account_manager import manager


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


# =========================================================
# CREATE ACCOUNT
# =========================================================

@router.post("/")
def create_account(account: AccountCreate):

    db = SessionLocal()

    try:

        existing = db.query(TelegramAccount).filter(
            TelegramAccount.phone == account.phone
        ).first()

        if existing:

            return {
                "success": False,
                "message": "Account already exists"
            }

        new_account = TelegramAccount(
            phone=account.phone,
            session_name=account.session_name,
            status="Disconnected"
        )

        db.add(new_account)
        db.commit()
        db.refresh(new_account)

        return {
            "success": True,
            "message": "Account created successfully",
            "id": new_account.id,
            "phone": new_account.phone,
            "session_name": new_account.session_name,
            "status": new_account.status
        }

    finally:

        db.close()


# =========================================================
# GET ALL ACCOUNTS
# =========================================================

@router.get("/")
def get_accounts():

    db = SessionLocal()

    try:

        accounts = db.query(TelegramAccount).all()

        return accounts

    finally:

        db.close()


# =========================================================
# DELETE ACCOUNT
# =========================================================

@router.delete("/{account_id}")
def delete_account(account_id: int):

    db = SessionLocal()

    try:

        account = db.query(TelegramAccount).filter(
            TelegramAccount.id == account_id
        ).first()

        if not account:

            return {
                "success": False,
                "message": "Account not found"
            }

        db.delete(account)
        db.commit()

        return {
            "success": True,
            "message": "Account deleted successfully"
        }

    finally:

        db.close()


# =========================================================
# UPDATE ACCOUNT STATUS
# =========================================================

@router.put("/{account_id}/status")
def update_status(
    account_id: int,
    status: str
):

    db = SessionLocal()

    try:

        account = db.query(TelegramAccount).filter(
            TelegramAccount.id == account_id
        ).first()

        if not account:

            return {
                "success": False,
                "message": "Account not found"
            }

        account.status = status

        db.commit()
        db.refresh(account)

        return {
            "success": True,
            "message": "Status updated successfully",
            "status": account.status
        }

    finally:

        db.close()


# =========================================================
# CONNECT ACCOUNT
# =========================================================

@router.post("/{account_id}/connect")
async def connect_account(account_id: int):

    db = SessionLocal()

    try:

        account = db.query(TelegramAccount).filter(
            TelegramAccount.id == account_id
        ).first()

        if not account:

            return {
                "success": False,
                "message": "Account not found"
            }

        # Connect using Telegram Account Manager
        client = await manager.connect(
            account.phone,
            account.session_name
        )
        

        # Check Telegram authorization
        authorized = await client.is_user_authorized()

        if not authorized:

            account.status = "Disconnected"

            db.commit()
            
            return {
                "success": False,
                "login_required": True,
                "message": "Account needs login"
            }

        # Get Telegram user information
        me = await client.get_me()

        # Update database status
        account.status = "Connected"

        db.commit()

        # Save activity log
        save_log(
            account.id,
            "CONNECT",
            "SUCCESS"
        )

        return {
            "success": True,
            "message": "Connected successfully",
            "name": me.first_name,
            "username": me.username
        }

    except Exception as e:

        print("CONNECT ERROR:", e)

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        db.close()


# =========================================================
# DISCONNECT ACCOUNT
# =========================================================

@router.post("/{account_id}/disconnect")
async def disconnect_account(account_id: int):

    db = SessionLocal()

    try:

        account = db.query(TelegramAccount).filter(
            TelegramAccount.id == account_id
        ).first()

        if not account:

            return {
                "success": False,
                "message": "Account not found"
            }

        # Disconnect from Telegram
        await manager.disconnect(
            account.session_name
        )

        # Update database
        account.status = "Disconnected"

        db.commit()

        # Save activity log
        save_log(
            account.id,
            "DISCONNECT",
            "SUCCESS"
        )

        return {
            "success": True,
            "message": "Disconnected successfully"
        }

    except Exception as e:

        print("DISCONNECT ERROR:", e)

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        db.close()


# =========================================================
# MANAGER STATUS
# =========================================================

@router.get("/manager/status")
def manager_status():

    return manager.get_status()


# =========================================================
# RUNNING ACCOUNTS
# =========================================================

@router.get("/running")
def running_accounts():

    return {
        "running_accounts": manager.get_running_accounts()
    }