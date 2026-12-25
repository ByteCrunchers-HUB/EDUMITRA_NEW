import pytest


async def _login(client, email: str, password: str = "EduMitra@2026") -> str:
    res = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_health(client):
    res = await client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_student_flow_syllabus_friction_companion(client):
    token = await _login(client, "student@aditya.edu.in")
    headers = {"Authorization": f"Bearer {token}"}

    # Dashboard
    dash = await client.get("/api/v1/student/dashboard", headers=headers)
    assert dash.status_code == 200
    d = dash.json()
    assert d["credits"]["required"] == 160
    assert d["profile"]["roll_number"] == "24A91A0501"
    assert len(d["enrolled_subjects"]) >= 3

    # Syllabus list + detail
    courses = (await client.get("/api/v1/syllabus/courses", headers=headers)).json()["courses"]
    ds = next(c for c in courses if c["code"] == "241CS003")
    detail = await client.get(f"/api/v1/syllabus/courses/{ds['id']}", headers=headers)
    assert detail.status_code == 200
    assert len(detail.json()["units"]) >= 3

    # Anonymous feedback with PII & contrastive clause
    fb = await client.post(
        "/api/v1/friction/feedback",
        headers=headers,
        json={
            "subject_id": ds["id"],
            "text": "My roll no 24A91A0501, email aarav@aditya.edu.in. I understand binary trees, but I struggle with inorder traversal.",
        },
    )
    assert fb.status_code == 201
    fb_data = fb.json()
    assert "[ROLL_NO]" in fb_data["scrubbed_preview"]
    assert "[EMAIL]" in fb_data["scrubbed_preview"]
    assert any(m["concept"] == "Inorder Traversal" and m["sentiment"] < 0 for m in fb_data["mapped_concepts"])

    # Friction insights
    fr = await client.get(f"/api/v1/friction/courses/{ds['id']}", headers=headers)
    assert fr.status_code == 200
    assert fr.json()["k_anonymity_met"] is True

    # AI Companion grounded answer + regulation guardrail
    comp = await client.post(
        "/api/v1/companion/ask",
        headers=headers,
        json={"subject_id": ds["id"], "query": "Explain inorder traversal step by step", "mode": "step_by_step"},
    )
    assert comp.status_code == 200
    assert len(comp.json()["citations"]) >= 1

    guard = await client.post(
        "/api/v1/companion/ask",
        headers=headers,
        json={"subject_id": ds["id"], "query": "What is the attendance condonation fee?", "mode": "explain"},
    )
    assert guard.status_code == 200
    assert "cannot confirm" in guard.json()["answer"].lower()


@pytest.mark.asyncio
async def test_rbac_enforcement_across_roles(client):
    student_token = await _login(client, "student@aditya.edu.in")
    faculty_token = await _login(client, "faculty@aditya.edu.in")
    proctor_token = await _login(client, "proctor@aditya.edu.in")
    coord_token = await _login(client, "coordinator@aditya.edu.in")

    # Student cannot access faculty or coordinator endpoints
    assert (await client.get("/api/v1/faculty/dashboard", headers={"Authorization": f"Bearer {student_token}"})).status_code == 403
    assert (await client.get("/api/v1/coordinator/analytics", headers={"Authorization": f"Bearer {student_token}"})).status_code == 403

    # Faculty, Proctor, Coordinator dashboards succeed
    assert (await client.get("/api/v1/faculty/dashboard", headers={"Authorization": f"Bearer {faculty_token}"})).status_code == 200
    mentees = await client.get("/api/v1/proctor/mentees", headers={"Authorization": f"Bearer {proctor_token}"})
    assert mentees.status_code == 200
    assert len(mentees.json()["mentees"]) >= 1
    assert (await client.get("/api/v1/coordinator/analytics", headers={"Authorization": f"Bearer {coord_token}"})).status_code == 200
