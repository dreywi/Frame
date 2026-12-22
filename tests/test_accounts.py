
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model


@pytest.mark.django_db
def test_registration(client):
    response = client.post(
        reverse("accounts:register"),
        {
            "username": "newuser",
            "email": "new@example.com",
            "first_name": "Новый",
            "last_name": "Пользователь",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        },
    )

    assert response.status_code == 302

    User = get_user_model()
    assert User.objects.filter(username="newuser").exists()


@pytest.mark.django_db
def test_login(client, django_user):
    response = client.post(
        reverse("accounts:login"),
        {
            "username": "testuser",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 302


@pytest.mark.django_db
def test_logout(authenticated_client):
    response = authenticated_client.post(
        reverse("accounts:logout")
    )

    assert response.status_code == 302
    assert not authenticated_client.session.get("_auth_user_id")


@pytest.mark.django_db
def test_register_page_available(client):
    response = client.get(reverse("accounts:register"))

    assert response.status_code == 200

@pytest.mark.django_db
def test_profile_requires_authentication(client):
    response = client.get(reverse("accounts:profile"))

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
def test_authenticated_user_can_open_profile(authenticated_client):
    response = authenticated_client.get(reverse("accounts:profile"))

    assert response.status_code == 200
    assert "testuser" in response.content.decode()


@pytest.mark.django_db
def test_user_password_is_hashed(django_user):
    assert django_user.password != "TestPassword123!"
    assert django_user.check_password("TestPassword123!")


@pytest.mark.django_db
def test_user_email_is_saved(django_user):
    assert django_user.email == "test@example.com"

@pytest.mark.django_db
def test_password_change_page_requires_authentication(client):
    response = client.get(reverse("accounts:password_change"))

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
def test_authenticated_user_can_open_password_change(authenticated_client):
    response = authenticated_client.get(
        reverse("accounts:password_change")
    )

    assert response.status_code == 200
