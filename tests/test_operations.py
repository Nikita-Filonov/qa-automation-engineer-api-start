import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from main import DATA_FILE, create_app

OPERATIONS = "/api/v1/operations"
COURSE_OPERATIONS = "/fakebank/accounts"


def test_get_operations(client: TestClient) -> None:
    response = client.get(OPERATIONS)
    operations = response.json()

    assert response.status_code == 200
    assert isinstance(operations, list) and operations
    assert operations == json.loads(DATA_FILE.read_bytes())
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


@pytest.mark.parametrize(
    "write_path,read_path",
    [
        (OPERATIONS, COURSE_OPERATIONS),
        (COURSE_OPERATIONS, OPERATIONS),
    ],
)
@pytest.mark.parametrize("debit,credit", [(59.999, None), (None, 123.4567)])
def test_create_operation(
    client: TestClient,
    operation_data: dict[str, object],
    write_path: str,
    read_path: str,
    debit: float | None,
    credit: float | None,
) -> None:
    initial = client.get(read_path).json()
    payload = {**operation_data, "debit": debit, "credit": credit}
    response = client.post(write_path, json={**payload, "id": initial[0]["id"]})

    assert response.status_code == 201
    created = response.json()
    assert type(created["id"]) is int
    assert created["id"] not in {operation["id"] for operation in initial}
    assert created == {**payload, "id": created["id"]}
    assert client.get(read_path).json() == [*initial, created]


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


def test_instances_are_isolated(
    client: TestClient, operation_data: dict[str, object]
) -> None:
    with TestClient(create_app()) as second_client:
        initial = second_client.get(OPERATIONS).json()
        assert client.post(OPERATIONS, json=operation_data).status_code == 201
        assert second_client.get(OPERATIONS).json() == initial


def test_restart_restores_seed(operation_data: dict[str, object]) -> None:
    seed = DATA_FILE.read_bytes()
    app = create_app()
    with TestClient(app) as client:
        assert client.post(OPERATIONS, json=operation_data).status_code == 201

    with TestClient(app) as restarted:
        assert restarted.get(OPERATIONS).json() == json.loads(seed)
        assert DATA_FILE.read_bytes() == seed
