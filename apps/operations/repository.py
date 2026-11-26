from pathlib import Path
from threading import Lock

from fastapi import Request
from pydantic import TypeAdapter

from apps.operations.schema import CreateOperationRequest, Operation


class OperationsRepository:
    def __init__(self, data_file: Path) -> None:
        self._operations = TypeAdapter(list[Operation]).validate_json(
            data_file.read_bytes()
        )
        self._next_id = max(operation.id for operation in self._operations) + 1
        self._lock = Lock()

    def get_operations(self) -> list[Operation]:
        with self._lock:
            return self._operations.copy()

    def create_operation(self, request: CreateOperationRequest) -> Operation:
        with self._lock:
            operation = Operation(id=self._next_id, **request.model_dump(by_alias=True))
            self._operations.append(operation)
            self._next_id += 1
            return operation


def get_operations_repository(request: Request) -> OperationsRepository:
    return request.app.state.operations_repository
