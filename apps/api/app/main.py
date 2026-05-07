from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import get_settings
from app.core.database import dispose_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings
    yield
    await dispose_db()

app = FastAPI(
    title=get_settings().app_name,
    description="API for verifying NAFDAC-registered medicines",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=get_settings().api_v1_prefix)


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    return {
        "service": get_settings().app_name,
        "environment": get_settings().environment,
        "status": "ok",
    }
