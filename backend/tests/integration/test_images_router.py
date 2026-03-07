"""
End-to-end tests — Images endpoints
POST   /api/images/upload
GET    /api/images/
DELETE /api/images/{image_id}
"""

import pytest
import httpx
import uuid
import base64

BASE_URL = "http://localhost:8000"

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


@pytest.fixture
def client():
    return httpx.Client(base_url=BASE_URL, timeout=30.0)


@pytest.fixture
def auth_headers(client):
    """Fresh user per test class — avoids state bleed between tests."""
    email = f"img_{uuid.uuid4().hex[:8]}@test.com"
    r = client.post("/api/auth/signup", json={
        "email": email, "password": "Pass123!", "full_name": "Img User"
    })
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def uploaded_image(client, auth_headers):
    """Upload one image and return its metadata."""
    r = client.post(
        "/api/images/upload",
        files={"file": ("scan.png", PNG, "image/png")},
        headers=auth_headers,
    )
    assert r.status_code == 201
    return r.json()


# ── Upload ────────────────────────────────────────────────────────────────────

class TestUpload:
    def test_png_returns_201(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert r.status_code == 201

    def test_jpeg_returns_201(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("xray.jpg", PNG, "image/jpeg")},
            headers=auth_headers,
        )
        assert r.status_code == 201

    def test_webp_returns_201(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("scan.webp", PNG, "image/webp")},
            headers=auth_headers,
        )
        assert r.status_code == 201

    def test_response_contains_id(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert "id" in r.json()

    def test_response_contains_url(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert "url" in r.json()

    def test_response_content_type_matches(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert r.json()["content_type"] == "image/png"

    def test_response_original_name_matches(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert r.json()["original_name"] == "chest.png"

    def test_response_file_size_is_positive(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        assert r.json()["file_size"] > 0

    def test_pdf_returns_400(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("doc.pdf", b"%PDF-1.4", "application/pdf")},
            headers=auth_headers,
        )
        assert r.status_code == 400

    def test_exe_returns_400(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("evil.exe", b"MZ\x90\x00", "application/x-msdownload")},
            headers=auth_headers,
        )
        assert r.status_code == 400

    def test_no_auth_returns_401_or_403(self, client):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
        )
        assert r.status_code in (401, 403)

    def test_invalid_token_returns_401(self, client):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers={"Authorization": "Bearer fake.token"},
        )
        assert r.status_code == 401

    def test_uploaded_file_url_is_accessible(self, client, auth_headers):
        r = client.post(
            "/api/images/upload",
            files={"file": ("chest.png", PNG, "image/png")},
            headers=auth_headers,
        )
        url    = r.json()["url"]
        file_r = client.get(url)
        assert file_r.status_code == 200


# ── List ──────────────────────────────────────────────────────────────────────

class TestListImages:
    def test_returns_200(self, client, auth_headers):
        r = client.get("/api/images/", headers=auth_headers)
        assert r.status_code == 200

    def test_returns_list(self, client, auth_headers):
        r = client.get("/api/images/", headers=auth_headers)
        assert isinstance(r.json(), list)

    def test_new_user_sees_empty_list(self, client):
        email = f"empty_{uuid.uuid4().hex[:8]}@test.com"
        r = client.post("/api/auth/signup", json={
            "email": email, "password": "Pass!", "full_name": "Empty"
        })
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
        images  = client.get("/api/images/", headers=headers).json()
        assert images == []

    def test_count_increases_after_upload(self, client, auth_headers):
        before = len(client.get("/api/images/", headers=auth_headers).json())
        client.post(
            "/api/images/upload",
            files={"file": ("new.png", PNG, "image/png")},
            headers=auth_headers,
        )
        after = len(client.get("/api/images/", headers=auth_headers).json())
        assert after == before + 1

    def test_each_image_has_required_fields(self, client, auth_headers):
        client.post(
            "/api/images/upload",
            files={"file": ("scan.png", PNG, "image/png")},
            headers=auth_headers,
        )
        images = client.get("/api/images/", headers=auth_headers).json()
        assert len(images) > 0
        for img in images:
            assert "id" in img
            assert "url" in img
            assert "filename" in img
            assert "file_size" in img
            assert "uploaded_at" in img

    def test_no_auth_returns_401_or_403(self, client):
        r = client.get("/api/images/")
        assert r.status_code in (401, 403)

    def test_users_cannot_see_each_others_images(self, client):
        # User A signs up and uploads
        email_a = f"a_{uuid.uuid4().hex[:8]}@test.com"
        r_a     = client.post("/api/auth/signup", json={
            "email": email_a, "password": "Pass!", "full_name": "A"
        })
        headers_a = {"Authorization": f"Bearer {r_a.json()['access_token']}"}
        client.post("/api/images/upload",
                    files={"file": ("a.png", PNG, "image/png")},
                    headers=headers_a)

        # User B signs up — should see empty list
        email_b = f"b_{uuid.uuid4().hex[:8]}@test.com"
        r_b     = client.post("/api/auth/signup", json={
            "email": email_b, "password": "Pass!", "full_name": "B"
        })
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}
        images_b  = client.get("/api/images/", headers=headers_b).json()

        # None of User A's image IDs should appear in User B's list
        ids_a = [img["id"] for img in client.get("/api/images/", headers=headers_a).json()]
        ids_b = [img["id"] for img in images_b]
        for img_id in ids_a:
            assert img_id not in ids_b


# ── Delete ────────────────────────────────────────────────────────────────────

class TestDeleteImage:
    def test_delete_returns_204(self, client, auth_headers, uploaded_image):
        r = client.delete(
            f"/api/images/{uploaded_image['id']}",
            headers=auth_headers,
        )
        assert r.status_code == 204

    def test_deleted_image_gone_from_list(self, client, auth_headers, uploaded_image):
        client.delete(f"/api/images/{uploaded_image['id']}", headers=auth_headers)
        ids = [img["id"] for img in client.get("/api/images/", headers=auth_headers).json()]
        assert uploaded_image["id"] not in ids

    def test_deleted_file_url_returns_404(self, client, auth_headers, uploaded_image):
        url = uploaded_image["url"]
        client.delete(f"/api/images/{uploaded_image['id']}", headers=auth_headers)
        assert client.get(url).status_code == 404

    def test_delete_nonexistent_returns_404(self, client, auth_headers):
        r = client.delete(f"/api/images/{uuid.uuid4()}", headers=auth_headers)
        assert r.status_code == 404

    def test_delete_invalid_uuid_returns_error(self, client, auth_headers):
        r = client.delete("/api/images/not-a-uuid", headers=auth_headers)
        assert r.status_code in (400, 422, 500)

    def test_no_auth_returns_401_or_403(self, client, uploaded_image):
        r = client.delete(f"/api/images/{uploaded_image['id']}")
        assert r.status_code in (401, 403)

    def test_cannot_delete_other_users_image(self, client):
        # User A uploads
        email_a = f"da_{uuid.uuid4().hex[:8]}@test.com"
        r_a     = client.post("/api/auth/signup", json={
            "email": email_a, "password": "Pass!", "full_name": "A"
        })
        headers_a = {"Authorization": f"Bearer {r_a.json()['access_token']}"}
        up        = client.post("/api/images/upload",
                                files={"file": ("a.png", PNG, "image/png")},
                                headers=headers_a)
        img_id = up.json()["id"]

        # User B tries to delete it
        email_b = f"db_{uuid.uuid4().hex[:8]}@test.com"
        r_b     = client.post("/api/auth/signup", json={
            "email": email_b, "password": "Pass!", "full_name": "B"
        })
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}

        r = client.delete(f"/api/images/{img_id}", headers=headers_b)
        assert r.status_code == 404