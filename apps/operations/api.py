from fastapi import APIRouter, status

from apps.operations.repository import OperationsRepository
from apps.operations.schema import CreateOperationRequest, Operation


def create_operations_router(repository: OperationsRepository) -> APIRouter:
    router = APIRouter(prefix="/api/v1/operations", tags=["Operations"])

    @router.get("")
    def get_operations_view() -> list[Operation]:
        return repository.get_operations()

    @router.post("", status_code=status.HTTP_201_CREATED)
    def create_operation_view(request: CreateOperationRequest) -> Operation:
        return repository.create_operation(request)

    return router
