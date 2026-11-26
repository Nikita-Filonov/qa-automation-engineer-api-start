from pathlib import Path
from threading import Lock

from pydantic import TypeAdapter

from apps.operations.schema import CreateOperationRequest, Operation


class OperationsRepository:
    def __init__(self) -> None:
        self._operations: list[Operation] = []
        self._next_id = 1
        self._lock = Lock()

    def load(self, data_file: Path) -> None:
        operations = TypeAdapter(list[Operation]).validate_json(data_file.read_bytes())
        next_id = max((operation.id for operation in operations), default=0) + 1
        with self._lock:
            self._operations = operations
            self._next_id = next_id

    def get_operations(self) -> list[Operation]:
        with self._lock:
            return self._operations.copy()

    def create_operation(self, request: CreateOperationRequest) -> Operation:
        with self._lock:
            operation = Operation(id=self._next_id, **request.model_dump(by_alias=True))
            self._operations.append(operation)
            self._next_id += 1
            return operation


operations_repository = OperationsRepository()
