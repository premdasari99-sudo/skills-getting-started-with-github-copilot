from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


def test_root_redirects_to_static_index(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_get_activities_returns_all_activities(client):
    # Arrange
    expected_activities = deepcopy(activities)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_for_activity_adds_participant(client):
    # Arrange
    email = "new.student@mergington.edu"
    path = "/activities/Chess%20Club/signup"

    # Act
    response = client.post(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Chess Club"
    }
    assert email in activities["Chess Club"]["participants"]


def test_signup_for_activity_rejects_duplicate_participant(client):
    # Arrange
    email = "michael@mergington.edu"
    path = "/activities/Chess%20Club/signup"

    # Act
    response = client.post(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up"}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/activities/Unknown%20Club/signup"),
        ("delete", "/activities/Unknown%20Club/unregister"),
    ],
)
def test_unknown_activity_returns_not_found(client, method, path):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.request(
        method,
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_from_activity_removes_participant(client):
    # Arrange
    email = "michael@mergington.edu"
    path = "/activities/Chess%20Club/unregister"

    # Act
    response = client.delete(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Chess Club"
    }
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_from_activity_rejects_missing_participant(client):
    # Arrange
    email = "missing@mergington.edu"
    path = "/activities/Chess%20Club/unregister"

    # Act
    response = client.delete(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Participant not found"}
