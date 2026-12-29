from fastapi.testclient import TestClient

INTERNAL_HEADERS = {"X-Internal-Api-Key": "test-internal-key-123"}


def test_analyze_resume_success(client: TestClient) -> None:
    res = client.post(
        "/api/v1/resumes/analyze",
        headers=INTERNAL_HEADERS,
        json={
            "candidateName": "Ada Lovelace",
            "targetRole": "Senior Full-Stack Engineer",
            "resumeText": (
                "Ada Lovelace has 6 years of experience building TypeScript, React, Node.js, "
                "NestJS, PostgreSQL, Redis, and Docker platforms on AWS."
            ),
        },
    )

    assert res.status_code == 200
    body = res.json()
    assert body["candidateName"] == "Ada Lovelace"
    assert body["targetRole"] == "Senior Full-Stack Engineer"
    assert "Ada Lovelace" in body["summary"]
    assert set(body["skills"]) >= {
        "TypeScript",
        "React",
        "Node.js",
        "NestJS",
        "PostgreSQL",
        "Redis",
        "Docker",
        "AWS",
    }
    assert body["experienceYears"] == 6
    assert 40 <= body["fitScore"] <= 98
    assert len(body["highlights"]) >= 2
    assert body["model"] == "fake-model"
    assert body["promptVersion"] == "resume_analyze@v1"


def test_analyze_resume_optional_fields_omitted(client: TestClient) -> None:
    res = client.post(
        "/api/v1/resumes/analyze",
        headers=INTERNAL_HEADERS,
        json={
            "targetRole": "Platform Engineer",
            "resumeText": (
                "Built reliable Kubernetes, FastAPI, Python, Tailwind, Prisma, and GraphQL "
                "services with automated testing."
            ),
        },
    )

    assert res.status_code == 200
    body = res.json()
    assert body["candidateName"] is None
    assert body["experienceYears"] is None
    assert set(body["skills"]) >= {
        "Kubernetes",
        "FastAPI",
        "Python",
        "Tailwind",
        "Prisma",
        "GraphQL",
    }
    assert 40 <= body["fitScore"] <= 98


def test_analyze_resume_validation_error_on_short_resume(client: TestClient) -> None:
    res = client.post(
        "/api/v1/resumes/analyze",
        headers=INTERNAL_HEADERS,
        json={
            "targetRole": "Backend Engineer",
            "resumeText": "Too short",
        },
    )

    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


def test_analyze_resume_requires_internal_api_key(client: TestClient) -> None:
    res = client.post(
        "/api/v1/resumes/analyze",
        json={
            "targetRole": "Backend Engineer",
            "resumeText": "Experienced Python and FastAPI engineer building APIs with PostgreSQL.",
        },
    )

    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"
