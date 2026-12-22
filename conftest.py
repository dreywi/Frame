
import pytest
from django.contrib.auth import get_user_model


@pytest.fixture
def django_user(db):
    User = get_user_model()
    return User.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="TestPassword123!",
    )


@pytest.fixture
def authenticated_client(client, django_user):
    client.login(
        username="testuser",
        password="TestPassword123!",
    )
    return client
