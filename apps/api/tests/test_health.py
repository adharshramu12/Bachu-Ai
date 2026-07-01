"""Foundation smoke tests.

These are intentionally DB-independent: the readiness probe catches connection
failures and reports them as a check, so the suite passes in CI without a live
Postgres while still exercising the full app + envelope contract.
"""

from __future__ import annotations

from httpx import AsyncClient


async def test_root(client: AsyncClient) -> None:
    resp = await client.get("/")
    assert resp.status_code == 200
    # "/" is the JSON meta index in split dev/deploy mode, or the bundled web UI
    # when the app is exported (single-binary build) — accept either.
    if resp.headers.get("content-type", "").startswith("application/json"):
        assert resp.json()["ok"] is True
    else:
        assert "text/html" in resp.headers.get("content-type", "")


async def test_health_liveness(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    assert body["data"]["status"] == "ok"
    assert body["data"]["service"] == "bachu-api"
    assert "uptimeSeconds" in body["data"]  # camelCase contract


async def test_readiness_reports_database_check(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/health/ready")
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    assert body["data"]["status"] in {"ready", "degraded"}
    assert any(check["name"] == "database" for check in body["data"]["checks"])


async def test_validation_error_envelope(client: AsyncClient) -> None:
    # Missing required `name` should yield the structured error envelope.
    resp = await client.post("/api/v1/organizations", json={})
    assert resp.status_code == 422
    body = resp.json()
    assert body["ok"] is False
    assert body["error"]["status"] == 422
    assert isinstance(body["error"]["issues"], list)
