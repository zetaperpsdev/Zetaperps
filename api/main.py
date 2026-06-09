import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents import Orchestrator
from core.notifier import notify_signals
from api.routes import signals, agents, health

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

_orchestrator: Orchestrator | None = None
_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _orchestrator, _task
    _orchestrator = Orchestrator()
    _orchestrator.on_signals(notify_signals)
    _task = asyncio.create_task(_orchestrator.run_loop(interval=60))
    yield
    if _task:
        _task.cancel()


app = FastAPI(
    title       = "Zetaperps API",
    description = "Solana Perps AI Agent Protocol — live signals from funding, momentum & liquidation agents",
    version     = "0.1.0",
    lifespan    = lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)

app.include_router(health.router,   prefix="/health",  tags=["health"])
app.include_router(signals.router,  prefix="/signals", tags=["signals"])
app.include_router(agents.router,   prefix="/agents",  tags=["agents"])


def get_orchestrator() -> Orchestrator:
    assert _orchestrator is not None
    return _orchestrator
