import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.announcements.models import Announcement

User = get_user_model()
URL = "/api/v1/announcements/"


@pytest.fixture
def user():
    return User.objects.create_user(username="alice", email="alice@example.com", password="x")


@pytest.fixture
def api(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.mark.django_db
def test_create_sets_author_from_token(api, user):
    response = api.post(
        URL, {"title": "Hello", "content": "First post", "author": "someone-else"}, format="json"
    )
    assert response.status_code == 201
    assert response.json()["author"] == "alice"
    assert Announcement.objects.get().author == user


@pytest.mark.django_db
def test_list_is_paginated_newest_first(api, user):
    Announcement.objects.create(author=user, title="Old", content="a")
    Announcement.objects.create(author=user, title="New", content="b")
    response = api.get(URL)
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    assert [a["title"] for a in body["results"]] == ["New", "Old"]


@pytest.mark.django_db
def test_title_and_content_required(api):
    response = api.post(URL, {}, format="json")
    assert response.status_code == 400
    assert set(response.json()["error"]["details"]) == {"title", "content"}


@pytest.mark.django_db
def test_requires_token():
    client = APIClient()
    assert client.get(URL).status_code == 401
    assert client.post(URL, {"title": "x", "content": "y"}).status_code == 401
