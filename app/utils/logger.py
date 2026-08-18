from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Log


def save_log(account_id: int, action: str, status: str):
    db: Session = SessionLocal()

    try:
        log = Log(
            account_id=account_id,
            action=action,
            status=status
        )

        db.add(log)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()