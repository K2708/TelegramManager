from fastapi import APIRouter, Query
from app.database import SessionLocal
from app.models import Log

router = APIRouter(
    prefix="/api/logs",
    tags=["Logs"]
)


@router.get("/")
def get_logs(
    limit: int = Query(default=100, ge=1, le=500)
):
    db = SessionLocal()

    try:
        logs = (
            db.query(Log)
            .order_by(Log.created_at.desc())
            .limit(limit)
            .all()
        )

        return {
            "success": True,
            "count": len(logs),
            "logs": [
                {
                    "id": log.id,
                    "account_id": log.account_id,
                    "action": log.action,
                    "status": log.status,
                    "created_at": (
                        log.created_at.isoformat()
                        if log.created_at
                        else None
                    )
                }
                for log in logs
            ]
        }

    finally:
        db.close()