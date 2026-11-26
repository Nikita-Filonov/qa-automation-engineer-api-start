from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from fastapi_offline import FastAPIOffline
from pydantic import BaseModel

from apps.operations.api import create_operations_router
from apps.operations.repository import OperationsRepository
from config import Settings


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def create_app() -> FastAPI:
    settings = Settings()
    repository = OperationsRepository()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        repository.load(settings.operations_file)
        yield

    app = FastAPIOffline(
        title="QA Automation Engineer API Start",
        lifespan=lifespan,
        redoc_url=None,
        swagger_ui_parameters={"validatorUrl": None},
    )
    app.include_router(create_operations_router(repository))

    @app.get("/health", tags=["Health"])
    def health_view() -> HealthResponse:
        return HealthResponse()

    return app


app = create_app()
