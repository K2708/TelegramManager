from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import engine, SessionLocal
from app.models import Base, TelegramAccount

from app.routers.accounts import router as accounts_router
from app.routers.posts import router as posts_router
from app.routers.join import router as join_router
from app.routers.search import router as search_router
from app.routers.groups import router as groups_router
from app.routers.send import router as send_router
from app.routers.login import router as login_router
from app.routers.extract import router as extract_router
from app.routers.logs import router as logs_router


app = FastAPI(
    title="Telegram Manager",
    version="1.0.0"
)


# =========================
# DATABASE
# =========================

Base.metadata.create_all(bind=engine)


# =========================
# ROUTERS
# =========================

app.include_router(accounts_router)
app.include_router(posts_router)
app.include_router(join_router)
app.include_router(search_router)
app.include_router(groups_router)
app.include_router(send_router)
app.include_router(login_router)
app.include_router(extract_router)
app.include_router(logs_router)

# =========================
# STATIC FILES
# =========================

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# =========================
# TEMPLATES
# =========================

templates = Jinja2Templates(
    directory="templates"
)


# =========================
# HOME
# =========================

@app.get("/")
def home():
    return {
        "message": "Telegram Manager API is Running"
    }


# =========================
# DASHBOARD
# =========================

@app.get(
    "/dashboard",
    response_class=HTMLResponse
)
def dashboard(request: Request):

    db = SessionLocal()

    try:

        accounts = db.query(TelegramAccount).all()

        total = len(accounts)

        connected = len([
            account
            for account in accounts
            if account.status == "Connected"
        ])

        disconnected = total - connected

        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={
                "accounts": accounts,
                "total": total,
                "connected": connected,
                "disconnected": disconnected
            }
        )

    finally:

        db.close()