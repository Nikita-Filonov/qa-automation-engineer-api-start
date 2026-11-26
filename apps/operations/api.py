from typing import Annotated

from fastapi import APIRouter, Depends, status

from apps.operations.repository import OperationsRepository, get_operations_repository
from apps.operations.schema import CreateOperationRequest, Operation

operations_router = APIRouter(tags=["Operations"])
Repository = Annotated[OperationsRepository, Depends(get_operations_repository)]


@operations_router.get("", response_model=list[Operation])
def get_operations_view(repository: Repository) -> list[Operation]:
    return repository.get_operations()


@operations_router.post(
    "", response_model=Operation, status_code=status.HTTP_201_CREATED
)
def create_operation_view(
    request: CreateOperationRequest, repository: Repository
) -> Operation:
    return repository.create_operation(request)
