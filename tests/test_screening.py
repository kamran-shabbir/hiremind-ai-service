import logging

import pytest
from fastapi.testclient import TestClient

INTERNAL_HEADERS = {"X-Internal-Api-Key": "test-internal-key-123"}


def test_rank_candidates_sorts_and_classifies(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    payload = {
        "jobTitle": "Senior Backend Engineer",
        "requiredSkills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
        "candidates": [
            {
                "id": "cand-weak",
                "name": "Charlie",
                "resumeText": "Frontend designer experienced with Figma and CSS.",
            },
            {
                "id": "cand-strong",
                "name": "Alice",
                "resumeText": "Built microservices using Python, FastAPI, PostgreSQL, and Docker.",
            },
            {
                "id": "cand-potential",
                "name": "Bob",
                "resumeText": "Backend engineer with 4 years of Python and PostgreSQL experience.",
            },
        ],
    }

    with caplog.at_level(logging.INFO):
        res = client.post("/api/v1/screening/rank", json=payload, headers=INTERNAL_HEADERS)

    assert res.status_code == 200
    body = res.json()
    assert body["jobTitle"] == "Senior Backend Engineer"
    assert body["model"] == "fake-model"
    assert body["promptVersion"] == "candidate_rank@v1"

    rankings = body["rankings"]
    assert [c["id"] for c in rankings] == ["cand-strong", "cand-potential", "cand-weak"]

    assert rankings[0]["matchScore"] == 100
    assert rankings[0]["matchedSkills"] == ["Python", "FastAPI", "PostgreSQL", "Docker"]
    assert rankings[0]["missingSkills"] == []
    assert rankings[0]["recommendation"] == "strong_fit"

    assert rankings[1]["matchScore"] == 50
    assert rankings[1]["matchedSkills"] == ["Python", "PostgreSQL"]
    assert rankings[1]["missingSkills"] == ["FastAPI", "Docker"]
    assert rankings[1]["recommendation"] == "potential"

    assert rankings[2]["matchScore"] == 0
    assert rankings[2]["matchedSkills"] == []
    assert rankings[2]["missingSkills"] == ["Python", "FastAPI", "PostgreSQL", "Docker"]
    assert rankings[2]["recommendation"] == "weak_fit"

    screening_logs = [
        record for record in caplog.records if record.message == "Candidate screening completed"
    ]
    assert len(screening_logs) == 1
    assert getattr(screening_logs[0], "prompt_version", None) == "candidate_rank@v1"
    assert getattr(screening_logs[0], "model", None) == "fake-model"


def test_rank_candidates_case_insensitive_matching(client: TestClient) -> None:
    payload = {
        "jobTitle": "ML Engineer",
        "requiredSkills": ["Python", "PyTorch", "FastAPI"],
        "candidates": [
            {
                "id": "cand-1",
                "name": "Ada",
                "resumeText": "Experienced with python, pytorch, and fastapi APIs.",
            }
        ],
    }

    res = client.post("/api/v1/screening/rank", json=payload, headers=INTERNAL_HEADERS)
    assert res.status_code == 200
    ranked = res.json()["rankings"][0]
    assert ranked["matchScore"] == 100
    assert ranked["matchedSkills"] == ["Python", "PyTorch", "FastAPI"]
    assert ranked["missingSkills"] == []
    assert ranked["recommendation"] == "strong_fit"


def test_rank_candidates_requires_internal_api_key(client: TestClient) -> None:
    payload = {
        "jobTitle": "Backend Engineer",
        "requiredSkills": ["Python"],
        "candidates": [
            {
                "id": "cand-1",
                "name": "Ada",
                "resumeText": "Python engineer with 5 years of production experience.",
            }
        ],
    }

    res = client.post("/api/v1/screening/rank", json=payload)
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"


@pytest.mark.parametrize(
    "payload",
    [
        {
            "jobTitle": "A",
            "requiredSkills": ["Python"],
            "candidates": [
                {
                    "id": "cand-1",
                    "name": "Ada",
                    "resumeText": "Python engineer with 5 years of experience.",
                }
            ],
        },
        {
            "jobTitle": "Backend Engineer",
            "requiredSkills": [],
            "candidates": [
                {
                    "id": "cand-1",
                    "name": "Ada",
                    "resumeText": "Python engineer with 5 years of experience.",
                }
            ],
        },
        {
            "jobTitle": "Backend Engineer",
            "requiredSkills": ["Python"],
            "candidates": [
                {
                    "id": "cand-1",
                    "name": "Ada",
                    "resumeText": "Too short",
                }
            ],
        },
    ],
)
def test_rank_candidates_validation_errors(client: TestClient, payload: dict[str, object]) -> None:
    res = client.post("/api/v1/screening/rank", json=payload, headers=INTERNAL_HEADERS)
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
