import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()
PASSWORD = "S3cure-pass-123"


@pytest.fixture
def api():
    return APIClient()


@pytest.mark.django_db
def test_register_login_and_me(api):
    response = api.post(
        "/api/v1/auth/register/",
        {"username": "alice", "email": "alice@example.com", "password": PASSWORD},
        format="json",
    )
    assert response.status_code == 201
    assert User.objects.get(username="alice").check_password(PASSWORD)

    response = api.post(
        "/api/v1/auth/login/", {"username": "alice", "password": PASSWORD}, format="json"
    )
    assert response.status_code == 200
    token = response.json()["token"]

    api.credentials(HTTP_AUTHORIZATION=f"Token {token}")
    response = api.get("/api/v1/auth/me/")
    assert response.status_code == 200
    assert response.json()["username"] == "alice"


@pytest.mark.django_db
def test_me_requires_token(api):
    assert api.get("/api/v1/auth/me/").status_code == 401


@pytest.mark.django_db
def test_email_must_be_unique(api):
    User.objects.create_user(username="alice", email="alice@example.com", password=PASSWORD)
    response = api.post(
        "/api/v1/auth/register/",
        {"username": "bob", "email": "alice@example.com", "password": PASSWORD},
        format="json",
    )
    assert response.status_code == 400
    assert "email" in response.json()["error"]["details"]
