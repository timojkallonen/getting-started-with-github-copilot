from collections.abc import Iterator
from copy import deepcopy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client() -> Iterator[TestClient]:
    original_activities = deepcopy(activities)
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        activities.clear()
        activities.update(original_activities)


def test_get_activities_returns_available_activities(client: TestClient) -> None:
    # Arrange
    activity_name = "Art Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json()[activity_name]["participants"] == []


def test_signup_adds_participant_to_activity(client: TestClient) -> None:
    # Arrange
    activity_name = "Art Club"
    email = "student@mergington.edu"
    activity_path = quote(activity_name, safe="")

    # Act
    signup_response = client.post(
        f"/activities/{activity_path}/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert signup_response.status_code == 200
    assert signup_response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }
    assert email in activities_response.json()[activity_name]["participants"]


def test_unregister_removes_participant_from_activity(client: TestClient) -> None:
    # Arrange
    activity_name = "Art Club"
    email = "student@mergington.edu"
    activity_path = quote(activity_name, safe="")
    activities[activity_name]["participants"].append(email)

    # Act
    unregister_response = client.delete(
        f"/activities/{activity_path}/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert unregister_response.status_code == 200
    assert unregister_response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert email not in activities_response.json()[activity_name]["participants"]
