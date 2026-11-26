from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_docs(client: TestClient) -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "SwaggerUIBundle" in response.text
    paths = client.get("/openapi.json").json()["paths"]
    operations = paths["/api/v1/operations"]
    assert "200" in operations["get"]["responses"]
    assert "201" in operations["post"]["responses"]
