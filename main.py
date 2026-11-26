from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi_offline import FastAPIOffline
from pydantic import BaseModel

from apps.operations.api import operations_router
from apps.operations.repository import OperationsRepository

DATA_FILE = Path(__file__).resolve().parent / "data" / "operations.json"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.operations_repository = OperationsRepository(DATA_FILE)
    yield


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def create_app() -> FastAPI:
    app = FastAPIOffline(
        title="QA Automation Engineer API Start",
        lifespan=lifespan,
        redoc_url=None,
        swagger_ui_parameters={"validatorUrl": None},
    )
    app.include_router(operations_router, prefix="/api/v1/operations")
    app.include_router(
        operations_router, prefix="/fakebank/accounts", include_in_schema=False
    )

    @app.get("/health", tags=["Health"])
    def health_view() -> HealthResponse:
        return HealthResponse()

    return app


app = create_app()
