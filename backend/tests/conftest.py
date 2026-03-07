"""
Requires the server to be running: uvicorn app.main:application --reload
"""

import pytest
import httpx
import base64

BASE_URL      = "http://localhost:8000"
TEST_EMAIL    = "testuser@radiology.com"
TEST_PASSWORD = "TestPass123!"
TEST_NAME     = "Test User"

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


@pytest.fixture(scope="session")
def client():
    return httpx.Client(base_url=BASE_URL, timeout=120.0)


@pytest.fixture(scope="session")
def auth_token(client):
    """Register or login and return a real JWT token."""
    r = client.post("/api/auth/signup", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "full_name": TEST_NAME,
    })
    if r.status_code == 409:
        r = client.post("/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        })
    assert r.status_code in (200, 201), f"Auth failed: {r.text}"
    return r.json()["access_token"]


@pytest.fixture(scope="session")
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture(scope="session")
def uploaded_image(client, auth_headers):
    """Upload a real PNG once and reuse the image_id across the session."""
    r = client.post(
        "/api/images/upload",
        files={"file": ("test_scan.png", PNG, "image/png")},
        headers=auth_headers,
    )
    assert r.status_code == 201, f"Upload failed: {r.text}"
    return r.json()