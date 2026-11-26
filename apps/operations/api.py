from fastapi import APIRouter, status

from apps.operations.repository import operations_repository
from apps.operations.schema import CreateOperationRequest, Operation


operations_router = APIRouter(prefix="/operations", tags=["Operations"])


@operations_router.get("")
def get_operations_view() -> list[Operation]:
    return operations_repository.get_operations()


@operations_router.post("", status_code=status.HTTP_201_CREATED)
def create_operation_view(request: CreateOperationRequest) -> Operation:
    return operations_repository.create_operation(request)
