from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.routers import auth, users, daily_activity

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)


@app.get("/health/live", tags=["Health"])
def check_liveness():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(daily_activity.router,prefix="/api/v1")