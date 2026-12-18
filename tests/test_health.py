from fastapi.testclient import TestClient


def test_health_ok(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "hiremind-ai-service", "version": "0.1.0"}
    assert res.headers["X-Request-Id"]


def test_unknown_route_uses_error_envelope(client: TestClient) -> None:
    res = client.get("/nope", headers={"X-Request-Id": "abc-123"})
    assert res.status_code == 404
    assert res.json() == {
        "error": {"code": "NOT_FOUND", "message": "Not Found", "requestId": "abc-123"}
    }


def test_v1_requires_internal_api_key(client: TestClient) -> None:
    res = client.get("/api/v1/ping")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"

    ok = client.get("/api/v1/ping", headers={"X-Internal-Api-Key": "test-internal-key-123"})
    assert ok.status_code == 200
    assert ok.json() == {"status": "ok"}
