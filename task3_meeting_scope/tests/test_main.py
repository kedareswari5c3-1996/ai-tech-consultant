
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == (
        "Meeting to Scope of Work API is running"
    )


def test_generate_sow():
    response = client.post(
        "/generate-sow",
        json={
            "client_name": "ABC Company",
            "project_name": "Support Portal",
            "transcript": (
                "Customers need to register and log in. "
                "Admins must manage support tickets."
            ),
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["client_name"] == "ABC Company"
    assert data["project_name"] == "Support Portal"
    assert len(data["deliverables"]) > 0
    assert data["requires_human_approval"] is True
    assert data["proposal_sent"] is False


def test_generate_sow_rejects_short_transcript():
    response = client.post(
        "/generate-sow",
        json={
            "client_name": "ABC Company",
            "project_name": "Support Portal",
            "transcript": "Short",
        },
    )

    assert response.status_code == 422


def test_compare_follow_up():
    response = client.post(
        "/compare-follow-up",
        json={
            "previous_scope": {
                "client_name": "ABC Company",
                "project_name": "Support Portal",
                "deliverables": ["User login"],
            },
            "follow_up_transcript": (
                "The client needs a dashboard and wants email notifications."
            ),
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert "added_requirements" in data
    assert "removed_requirements" in data
    assert data["requires_human_review"] is True


def test_proposal_requires_approval():
    response = client.post("/approve-proposal?approved=false")

    assert response.status_code == 400
    assert "approval is required" in response.json()["detail"].lower()


def test_proposal_approval_does_not_send_email():
    response = client.post("/approve-proposal?approved=true")

    assert response.status_code == 200
    data = response.json()
    assert data["approved"] is True
    assert data["proposal_sent"] is False
