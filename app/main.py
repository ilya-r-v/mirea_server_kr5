import os
from fastapi import FastAPI
from app.routers import tasks, users, admin, websocket
from app.schemas import HealthOut

app = FastAPI(title="Task Manager API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)


@app.get("/health", response_model=HealthOut, tags=["health"])
def health():
    env = os.getenv("APP_ENV", "local")
    return HealthOut(status="ok", env=env)