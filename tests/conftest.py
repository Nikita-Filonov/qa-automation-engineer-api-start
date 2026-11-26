from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as client:
        yield client


@pytest.fixture
def operation_data() -> dict[str, object]:
    return {
        "transactionDate": "2024-01-15",
        "description": "Обед в кафе",
        "category": "food",
        "debit": 59.999,
        "credit": None,
    }
