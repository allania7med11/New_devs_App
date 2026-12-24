import os
from typing import Iterator

import pytest
import redis
from fastapi.testclient import TestClient
from httpx import Response

from app.core.auth import authenticate_request
from app.main import app
from app.models.auth import AuthenticatedUser

# ── Test constants ───────────────────────────────────────────────

LOGIN_URL = "/api/v1/auth/login"
SUMMARY_URL = "/api/v1/dashboard/summary"
PROPERTIES_URL = "/api/v1/dashboard/properties"

# Seeded client accounts (ASSIGNMENT.md, app/api/v1/login.py)
CLIENT_A_EMAIL = "sunset@propertyflow.com"
CLIENT_A_PASSWORD = "client_a_2024"
CLIENT_B_EMAIL = "ocean@propertyflow.com"
CLIENT_B_PASSWORD = "client_b_2024"

USER_WITHOUT_TENANT = AuthenticatedUser(
    id="user-no-tenant",
    email="no-tenant@propertyflow.com",
    permissions=[],
    cities=[],
    is_admin=False,
    tenant_id=None,
)


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    """Log in through the real endpoint and return the Authorization header."""
    response = client.post(LOGIN_URL, json={"email": email, "password": password})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


# ── Fixtures ─────────────────────────────────────────────────────


@pytest.fixture(autouse=True)
def empty_revenue_cache() -> Iterator[None]:
    """Start every test with an empty Redis, so no test depends on another's cache."""
    cache = redis.Redis.from_url(os.environ["REDIS_URL"])
    cache.flushdb()
    yield
    cache.flushdb()


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """The real app, backed by the seeded Postgres and Redis from docker-compose."""
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def client_a(client: TestClient) -> "_Session":
    """Logged in as Client A (Sunset Properties, tenant-a)."""
    return _Session(client, _login(client, CLIENT_A_EMAIL, CLIENT_A_PASSWORD))


@pytest.fixture(scope="session")
def client_b(client: TestClient) -> "_Session":
    """Logged in as Client B (Ocean Rentals, tenant-b)."""
    return _Session(client, _login(client, CLIENT_B_EMAIL, CLIENT_B_PASSWORD))


@pytest.fixture()
def client_without_tenant(client: TestClient) -> Iterator[TestClient]:
    """A signed-in user with no tenant."""
    # No such user is seeded and login only issues tenant tokens, so this one case overrides auth.
    app.dependency_overrides[authenticate_request] = lambda: USER_WITHOUT_TENANT
    yield client
    app.dependency_overrides.clear()


class _Session:
    """The shared client, sending one user's token on every GET."""

    def __init__(self, client: TestClient, headers: dict[str, str]) -> None:
        self._client = client
        self._headers = headers

    def get(self, url: str, **kwargs) -> Response:
        return self._client.get(url, headers=self._headers, **kwargs)
