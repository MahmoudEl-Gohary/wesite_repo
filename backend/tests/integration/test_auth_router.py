"""
End-to-end tests — Auth endpoints
POST /api/auth/signup
POST /api/auth/login
GET  /api/auth/me
"""

import pytest
import httpx
import uuid

BASE_URL = "http://localhost:8000"


@pytest.fixture
def client():
    return httpx.Client(base_url=BASE_URL, timeout=30.0)


# ── Signup ────────────────────────────────────────────────────────────────────

class TestSignup:
    def test_returns_201(self, client):
        r = client.post("/api/auth/signup", json={
            "email": f"signup_{uuid.uuid4().hex[:8]}@test.com",
            "password": "TestPass123!",
            "full_name": "Test User",
        })
        assert r.status_code == 201

    def test_returns_jwt_token(self, client):
        r = client.post("/api/auth/signup", json={
            "email": f"jwt_{uuid.uuid4().hex[:8]}@test.com",
            "password": "TestPass123!",
            "full_name": "Test User",
        })
        data = r.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 20

    def test_duplicate_email_returns_409(self, client):
        email = f"dup_{uuid.uuid4().hex[:8]}@test.com"
        client.post("/api/auth/signup", json={
            "email": email, "password": "pass", "full_name": "User"
        })
        r = client.post("/api/auth/signup", json={
            "email": email, "password": "pass", "full_name": "User"
        })
        assert r.status_code == 409

    def test_invalid_email_returns_422(self, client):
        r = client.post("/api/auth/signup", json={
            "email": "not-an-email",
            "password": "pass",
            "full_name": "User",
        })
        assert r.status_code == 422

    def test_missing_full_name_returns_422(self, client):
        r = client.post("/api/auth/signup", json={
            "email": f"{uuid.uuid4().hex[:8]}@test.com",
            "password": "pass",
        })
        assert r.status_code == 422

    def test_missing_password_returns_422(self, client):
        r = client.post("/api/auth/signup", json={
            "email": f"{uuid.uuid4().hex[:8]}@test.com",
            "full_name": "User",
        })
        assert r.status_code == 422

    def test_missing_email_returns_422(self, client):
        r = client.post("/api/auth/signup", json={
            "password": "pass",
            "full_name": "User",
        })
        assert r.status_code == 422

    def test_empty_body_returns_422(self, client):
        r = client.post("/api/auth/signup", json={})
        assert r.status_code == 422


# ── Login ─────────────────────────────────────────────────────────────────────

class TestLogin:
    @pytest.fixture(autouse=True)
    def registered_user(self, client):
        self.email    = f"login_{uuid.uuid4().hex[:8]}@test.com"
        self.password = "LoginPass123!"
        client.post("/api/auth/signup", json={
            "email": self.email,
            "password": self.password,
            "full_name": "Login User",
        })

    def test_returns_200(self, client):
        r = client.post("/api/auth/login", json={
            "email": self.email,
            "password": self.password,
        })
        assert r.status_code == 200

    def test_returns_access_token(self, client):
        r = client.post("/api/auth/login", json={
            "email": self.email,
            "password": self.password,
        })
        data = r.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_wrong_password_returns_401(self, client):
        r = client.post("/api/auth/login", json={
            "email": self.email,
            "password": "WrongPassword!",
        })
        assert r.status_code == 401

    def test_nonexistent_email_returns_401(self, client):
        r = client.post("/api/auth/login", json={
            "email": "nobody@nowhere.com",
            "password": "pass",
        })
        assert r.status_code == 401

    def test_wrong_email_case_returns_401(self, client):
        """Email lookup should be case-sensitive."""
        r = client.post("/api/auth/login", json={
            "email": self.email.upper(),
            "password": self.password,
        })
        assert r.status_code == 401

    def test_empty_password_returns_401(self, client):
        r = client.post("/api/auth/login", json={
            "email": self.email,
            "password": "",
        })
        assert r.status_code == 401

    def test_invalid_email_format_returns_422(self, client):
        r = client.post("/api/auth/login", json={
            "email": "not-an-email",
            "password": "pass",
        })
        assert r.status_code == 422


# ── /me ───────────────────────────────────────────────────────────────────────

class TestMe:
    @pytest.fixture(autouse=True)
    def setup(self, client):
        self.email = f"me_{uuid.uuid4().hex[:8]}@test.com"
        r = client.post("/api/auth/signup", json={
            "email": self.email,
            "password": "MePass123!",
            "full_name": "Me User",
        })
        self.token   = r.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def test_returns_200(self, client):
        r = client.get("/api/auth/me", headers=self.headers)
        assert r.status_code == 200

    def test_returns_correct_email(self, client):
        r = client.get("/api/auth/me", headers=self.headers)
        assert r.json()["email"] == self.email

    def test_returns_full_name(self, client):
        r = client.get("/api/auth/me", headers=self.headers)
        assert r.json()["full_name"] == "Me User"

    def test_returns_role(self, client):
        r = client.get("/api/auth/me", headers=self.headers)
        assert r.json()["role"] == "radiologist"

    def test_returns_id(self, client):
        r = client.get("/api/auth/me", headers=self.headers)
        assert "id" in r.json()

    def test_no_token_returns_401_or_403(self, client):
        r = client.get("/api/auth/me")
        assert r.status_code in (401, 403)

    def test_invalid_token_returns_401(self, client):
        r = client.get("/api/auth/me", headers={"Authorization": "Bearer fake.token.here"})
        assert r.status_code == 401

    def test_malformed_header_returns_401_or_403(self, client):
        r = client.get("/api/auth/me", headers={"Authorization": "NotBearer abc"})
        assert r.status_code in (401, 403)

    def test_token_from_login_works_for_me(self, client):
        """Token obtained via login (not signup) should also work."""
        login_r = client.post("/api/auth/login", json={
            "email": self.email,
            "password": "MePass123!",
        })
        login_token   = login_r.json()["access_token"]
        login_headers = {"Authorization": f"Bearer {login_token}"}
        r = client.get("/api/auth/me", headers=login_headers)
        assert r.status_code == 200
        assert r.json()["email"] == self.email