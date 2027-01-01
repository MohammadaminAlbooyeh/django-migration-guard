from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from src.api.routes import agent, approval, health
from src.database.connection import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(
    title="agent-gate",
    description="Human approval and cost limits for AI agent tool calls",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(health.router)
app.include_router(agent.router)
app.include_router(approval.router)
