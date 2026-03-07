"""
End-to-end tests — Analysis endpoints
POST /api/analysis/report
POST /api/analysis/qa
GET  /api/analysis/history
GET  /api/analysis/{analysis_id}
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
    # Long timeout — real model inference can take time
    return httpx.Client(base_url=BASE_URL, timeout=120.0)


@pytest.fixture
def auth_headers(client):
    """Fresh user per test class."""
    email = f"ana_{uuid.uuid4().hex[:8]}@test.com"
    r = client.post("/api/auth/signup", json={
        "email": email, "password": "Pass123!", "full_name": "Analysis User"
    })
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def image_id(client, auth_headers):
    """Upload one image and return its id."""
    r = client.post(
        "/api/images/upload",
        files={"file": ("scan.png", PNG, "image/png")},
        headers=auth_headers,
    )
    assert r.status_code == 201, f"Upload failed: {r.text}"
    return r.json()["id"]


@pytest.fixture
def report(client, auth_headers, image_id):
    """Generate one report and return the full response body."""
    r = client.post("/api/analysis/report", json={
        "image_id": image_id,
    }, headers=auth_headers)
    assert r.status_code == 201, f"Report failed: {r.text}"
    return r.json()


# ── Report Generation ─────────────────────────────────────────────────────────

class TestReportGeneration:
    def test_returns_201(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.status_code == 201

    def test_response_has_id(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert "id" in r.json()

    def test_type_is_report(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.json()["type"] == "report"

    def test_status_is_completed(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.json()["status"] == "completed"

    def test_findings_is_nonempty_string(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        findings = r.json()["findings"]
        assert findings is not None
        assert isinstance(findings, str)
        assert len(findings) > 10

    def test_confidence_is_present(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.json()["confidence"] is not None

    def test_analysis_time_ms_is_positive(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.json()["analysis_time_ms"] > 0

    def test_image_name_matches_upload(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.json()["image_name"] == "scan.png"

    def test_patient_id_and_body_part_stored(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report", json={
            "image_id": image_id,
            "patient_id": "P001",
            "body_part": "Chest",
        }, headers=auth_headers)
        data = r.json()
        assert data["patient_id"] == "P001"
        assert data["body_part"] == "Chest"

    def test_optional_fields_default_to_none(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/report",
                        json={"image_id": image_id},
                        headers=auth_headers)
        data = r.json()
        assert data["patient_id"] is None
        assert data["body_part"] is None

    def test_nonexistent_image_returns_404(self, client, auth_headers):
        r = client.post("/api/analysis/report",
                        json={"image_id": str(uuid.uuid4())},
                        headers=auth_headers)
        assert r.status_code == 404

    def test_other_users_image_returns_404(self, client):
        # User A uploads an image
        email_a = f"ra_{uuid.uuid4().hex[:8]}@test.com"
        r_a     = client.post("/api/auth/signup", json={
            "email": email_a, "password": "Pass!", "full_name": "A"
        })
        headers_a = {"Authorization": f"Bearer {r_a.json()['access_token']}"}
        up        = client.post("/api/images/upload",
                                files={"file": ("a.png", PNG, "image/png")},
                                headers=headers_a)
        img_id = up.json()["id"]

        # User B tries to generate a report on it
        email_b = f"rb_{uuid.uuid4().hex[:8]}@test.com"
        r_b     = client.post("/api/auth/signup", json={
            "email": email_b, "password": "Pass!", "full_name": "B"
        })
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}

        r = client.post("/api/analysis/report",
                        json={"image_id": img_id},
                        headers=headers_b)
        assert r.status_code == 404

    def test_no_auth_returns_401_or_403(self, client, image_id):
        r = client.post("/api/analysis/report", json={"image_id": image_id})
        assert r.status_code in (401, 403)

    def test_missing_image_id_returns_422(self, client, auth_headers):
        r = client.post("/api/analysis/report", json={}, headers=auth_headers)
        assert r.status_code == 422


# ── Q&A ───────────────────────────────────────────────────────────────────────

class TestQA:
    def test_returns_201(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "What do you see in this image?",
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_type_is_qa(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Describe the image.",
        }, headers=auth_headers)
        assert r.json()["type"] == "qa"

    def test_response_has_two_messages(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Is there a fracture?",
        }, headers=auth_headers)
        assert len(r.json()["qa_messages"]) == 2

    def test_messages_have_user_and_ai_roles(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Describe the findings.",
        }, headers=auth_headers)
        roles = [m["role"] for m in r.json()["qa_messages"]]
        assert "user" in roles
        assert "ai" in roles

    def test_user_message_matches_question(self, client, auth_headers, image_id):
        question = "What is the bone density?"
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": question,
        }, headers=auth_headers)
        messages  = r.json()["qa_messages"]
        user_msg  = next(m for m in messages if m["role"] == "user")
        assert user_msg["content"] == question

    def test_ai_response_is_nonempty(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "What is visible?",
        }, headers=auth_headers)
        messages = r.json()["qa_messages"]
        ai_msg   = next(m for m in messages if m["role"] == "ai")
        assert len(ai_msg["content"]) > 10

    def test_each_message_has_id_and_timestamp(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Describe it.",
        }, headers=auth_headers)
        for msg in r.json()["qa_messages"]:
            assert "id" in msg
            assert "created_at" in msg

    def test_conversation_continues_with_analysis_id(self, client, auth_headers, image_id):
        # First question — creates the analysis
        r1 = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "First question.",
        }, headers=auth_headers)
        analysis_id = r1.json()["id"]

        # Second question — continues same analysis
        r2 = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Follow up question.",
            "analysis_id": analysis_id,
        }, headers=auth_headers)
        assert r2.json()["id"] == analysis_id
        assert len(r2.json()["qa_messages"]) == 4  # 2 per question

    def test_nonexistent_image_returns_404(self, client, auth_headers):
        r = client.post("/api/analysis/qa", json={
            "image_id": str(uuid.uuid4()),
            "question": "What do you see?",
        }, headers=auth_headers)
        assert r.status_code == 404

    def test_nonexistent_analysis_id_returns_404(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Question.",
            "analysis_id": str(uuid.uuid4()),
        }, headers=auth_headers)
        assert r.status_code == 404

    def test_no_auth_returns_401_or_403(self, client, image_id):
        r = client.post("/api/analysis/qa", json={
            "image_id": image_id,
            "question": "Question.",
        })
        assert r.status_code in (401, 403)

    def test_missing_question_returns_422(self, client, auth_headers, image_id):
        r = client.post("/api/analysis/qa",
                        json={"image_id": image_id},
                        headers=auth_headers)
        assert r.status_code == 422


# ── History ───────────────────────────────────────────────────────────────────

class TestHistory:
    def test_returns_200(self, client, auth_headers):
        r = client.get("/api/analysis/history", headers=auth_headers)
        assert r.status_code == 200

    def test_has_all_pagination_fields(self, client, auth_headers):
        r    = client.get("/api/analysis/history", headers=auth_headers)
        data = r.json()
        assert "items"    in data
        assert "total"    in data
        assert "page"     in data
        assert "per_page" in data
        assert "pages"    in data

    def test_items_is_a_list(self, client, auth_headers):
        r = client.get("/api/analysis/history", headers=auth_headers)
        assert isinstance(r.json()["items"], list)

    def test_filter_by_report_type(self, client, auth_headers, image_id):
        # Create a report first so there's something to filter
        client.post("/api/analysis/report",
                    json={"image_id": image_id},
                    headers=auth_headers)
        r = client.get("/api/analysis/history?type=report", headers=auth_headers)
        for item in r.json()["items"]:
            assert item["type"] == "report"

    def test_filter_by_qa_type(self, client, auth_headers, image_id):
        client.post("/api/analysis/qa",
                    json={"image_id": image_id, "question": "Test?"},
                    headers=auth_headers)
        r = client.get("/api/analysis/history?type=qa", headers=auth_headers)
        for item in r.json()["items"]:
            assert item["type"] == "qa"

    def test_pagination_per_page_respected(self, client, auth_headers):
        r    = client.get("/api/analysis/history?page=1&per_page=2", headers=auth_headers)
        data = r.json()
        assert data["per_page"] == 2
        assert data["page"] == 1
        assert len(data["items"]) <= 2

    def test_sort_newest_default(self, client, auth_headers, image_id):
        # Generate two reports
        r1 = client.post("/api/analysis/report",
                         json={"image_id": image_id},
                         headers=auth_headers)
        r2 = client.post("/api/analysis/report",
                         json={"image_id": image_id},
                         headers=auth_headers)
        history = client.get("/api/analysis/history", headers=auth_headers).json()["items"]
        if len(history) >= 2:
            assert history[0]["created_at"] >= history[1]["created_at"]

    def test_no_auth_returns_401_or_403(self, client):
        r = client.get("/api/analysis/history")
        assert r.status_code in (401, 403)

    def test_users_cannot_see_each_others_history(self, client):
        # User A creates an analysis
        email_a = f"ha_{uuid.uuid4().hex[:8]}@test.com"
        r_a     = client.post("/api/auth/signup", json={
            "email": email_a, "password": "Pass!", "full_name": "A"
        })
        headers_a = {"Authorization": f"Bearer {r_a.json()['access_token']}"}
        up        = client.post("/api/images/upload",
                                files={"file": ("a.png", PNG, "image/png")},
                                headers=headers_a)
        client.post("/api/analysis/report",
                    json={"image_id": up.json()["id"]},
                    headers=headers_a)

        # User B history should be empty
        email_b = f"hb_{uuid.uuid4().hex[:8]}@test.com"
        r_b     = client.post("/api/auth/signup", json={
            "email": email_b, "password": "Pass!", "full_name": "B"
        })
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}
        history_b = client.get("/api/analysis/history", headers=headers_b).json()
        assert history_b["total"] == 0


# ── Analysis Detail ───────────────────────────────────────────────────────────

class TestAnalysisDetail:
    def test_get_by_id_returns_200(self, client, auth_headers, report):
        r = client.get(f"/api/analysis/{report['id']}", headers=auth_headers)
        assert r.status_code == 200

    def test_get_by_id_returns_correct_record(self, client, auth_headers, report):
        r = client.get(f"/api/analysis/{report['id']}", headers=auth_headers)
        assert r.json()["id"] == report["id"]

    def test_get_by_id_has_findings(self, client, auth_headers, report):
        r = client.get(f"/api/analysis/{report['id']}", headers=auth_headers)
        assert r.json()["findings"] is not None

    def test_get_by_id_has_image_name(self, client, auth_headers, report):
        r = client.get(f"/api/analysis/{report['id']}", headers=auth_headers)
        assert r.json()["image_name"] == "scan.png"

    def test_nonexistent_id_returns_404(self, client, auth_headers):
        r = client.get(f"/api/analysis/{uuid.uuid4()}", headers=auth_headers)
        assert r.status_code == 404

    def test_no_auth_returns_401_or_403(self, client, report):
        r = client.get(f"/api/analysis/{report['id']}")
        assert r.status_code in (401, 403)

    def test_cannot_access_other_users_analysis(self, client):
        # User A creates a report
        email_a = f"aa_{uuid.uuid4().hex[:8]}@test.com"
        r_a     = client.post("/api/auth/signup", json={
            "email": email_a, "password": "Pass!", "full_name": "A"
        })
        headers_a = {"Authorization": f"Bearer {r_a.json()['access_token']}"}
        up        = client.post("/api/images/upload",
                                files={"file": ("a.png", PNG, "image/png")},
                                headers=headers_a)
        report    = client.post("/api/analysis/report",
                                json={"image_id": up.json()["id"]},
                                headers=headers_a)
        analysis_id = report.json()["id"]

        # User B tries to read it
        email_b = f"ab_{uuid.uuid4().hex[:8]}@test.com"
        r_b     = client.post("/api/auth/signup", json={
            "email": email_b, "password": "Pass!", "full_name": "B"
        })
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}

        r = client.get(f"/api/analysis/{analysis_id}", headers=headers_b)
        assert r.status_code == 404