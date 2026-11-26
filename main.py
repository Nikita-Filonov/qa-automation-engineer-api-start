from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from fastapi_offline import FastAPIOffline
from pydantic import BaseModel

from apps.operations.api import operations_router
from apps.operations.repository import operations_repository
from config import settings


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    operations_repository.load(settings.operations_file)
    yield


app = FastAPIOffline(
    title="QA Automation Engineer API Start",
    lifespan=lifespan,
    redoc_url=None,
    swagger_ui_parameters={"validatorUrl": None},
)

app.include_router(operations_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_view() -> HealthResponse:
    return HealthResponse()
