import json
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context

import pytest
from fastapi.testclient import TestClient

from config import settings
from main import app

OPERATIONS = "/api/v1/operations"


def test_get_operations(client: TestClient) -> None:
    response = client.get(OPERATIONS)
    operations = response.json()

    assert response.status_code == 200
    assert isinstance(operations, list) and operations
    assert operations == json.loads(settings.operations_file.read_bytes())
    assert len({operation["id"] for operation in operations}) == len(operations)
    for operation in operations:
        assert set(operation) == {
            "id",
            "transactionDate",
            "description",
            "category",
            "debit",
            "credit",
        }
        assert type(operation["id"]) is int
        for field in ("transactionDate", "description", "category"):
            assert isinstance(operation[field], str)
        for field in ("debit", "credit"):
            assert operation[field] is None or type(operation[field]) in (int, float)


@pytest.mark.parametrize("debit,credit", [(59.999, None), (None, 123.4567)])
def test_create_operation(
    client: TestClient,
    operation_data: dict[str, object],
    debit: float | None,
    credit: float | None,
) -> None:
    initial = client.get(OPERATIONS).json()
    payload = {**operation_data, "debit": debit, "credit": credit}
    response = client.post(OPERATIONS, json={**payload, "id": initial[0]["id"]})

    assert response.status_code == 201
    created = response.json()
    assert type(created["id"]) is int
    assert created["id"] not in {operation["id"] for operation in initial}
    assert created == {**payload, "id": created["id"]}
    assert client.get(OPERATIONS).json() == [*initial, created]


def test_concurrent_creates(
    client: TestClient, operation_data: dict[str, object]
) -> None:
    initial = client.get(OPERATIONS).json()

    def create(index: int) -> dict[str, object]:
        payload = {**operation_data, "description": str(index)}
        response = client.post(OPERATIONS, json=payload)
        assert response.status_code == 201
        return response.json()

    with ThreadPoolExecutor(max_workers=8) as pool:
        created = list(pool.map(create, range(24)))

    operations = client.get(OPERATIONS).json()
    assert len(operations) == len(initial) + len(created)
    assert len({op["id"] for op in operations}) == len(operations)
    assert all(op in operations for op in [*initial, *created])


@pytest.mark.parametrize(
    "invalid_fields", [{"debit": "food"}, {"transactionDate": None}]
)
def test_invalid_operation(
    client: TestClient,
    operation_data: dict[str, object],
    invalid_fields: dict[str, object],
) -> None:
    initial = client.get(OPERATIONS).json()

    assert (
        client.post(OPERATIONS, json={**operation_data, **invalid_fields}).status_code
        == 422
    )
    assert client.post(OPERATIONS, json={}).status_code == 422
    assert client.get(OPERATIONS).json() == initial


def read_operations_in_new_process() -> list[dict[str, object]]:
    with TestClient(app) as client:
        return client.get(OPERATIONS).json()


def test_server_processes_are_isolated(
    client: TestClient, operation_data: dict[str, object]
) -> None:
    initial = client.get(OPERATIONS).json()
    response = client.post(OPERATIONS, json=operation_data)
    assert response.status_code == 201
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        assert pool.submit(read_operations_in_new_process).result() == initial
    assert client.get(OPERATIONS).json() == [*initial, response.json()]


def test_restart_restores_seed(operation_data: dict[str, object]) -> None:
    data_file = settings.operations_file
    seed = data_file.read_bytes()
    with TestClient(app) as client:
        assert client.post(OPERATIONS, json=operation_data).status_code == 201

    with TestClient(app) as restarted:
        assert restarted.get(OPERATIONS).json() == json.loads(seed)
        assert data_file.read_bytes() == seed
