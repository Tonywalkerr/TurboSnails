from sqlalchemy import select

from app.config import settings
from app.models import User


def test_register_success(client, db_session):
    response = client.post(
        "/auth/register",
        data={
            "username": "newuser",
            "email": "new@example.com",
            "password": "secret123",
            "password_confirm": "secret123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/auth/register?success=1"

    user = db_session.scalar(select(User).where(User.username == "newuser"))
    assert user is not None
    assert user.email == "new@example.com"
    assert user.role == "user"
    assert user.password_hash.startswith("$argon2id$")


def test_register_duplicate_username(client, user):
    response = client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "other@example.com",
            "password": "secret123",
            "password_confirm": "secret123",
        },
    )
    assert response.status_code == 422
    assert "уже занят" in response.text


def test_register_duplicate_email(client, user):
    response = client.post(
        "/auth/register",
        data={
            "username": "otheruser",
            "email": "test@example.com",
            "password": "secret123",
            "password_confirm": "secret123",
        },
    )
    assert response.status_code == 422
    assert "уже зарегистрирован" in response.text


def test_login_page(client):
    response = client.get("/auth/login")
    assert response.status_code == 200
    assert "Вход" in response.text


def test_login_wrong_password(client, user):
    response = client.post(
        "/auth/login",
        data={"identifier": "testuser", "password": "wrong-password"},
        follow_redirects=False,
    )
    assert response.status_code == 401
    assert "Неверный username/e-mail или пароль" in response.text
    assert client.cookies.get(settings.session_cookie) is None


def test_login_success_by_username(client, user):
    response = client.post(
        "/auth/login",
        data={"identifier": "testuser", "password": "secret123"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert client.cookies.get(settings.session_cookie) is not None

    response = client.get("/training")
    assert response.status_code == 200


def test_login_success_by_email(client, user):
    response = client.post(
        "/auth/login",
        data={"identifier": "TEST@example.com", "password": "secret123"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert client.get("/logbook").status_code == 200


def test_login_already_logged_in_redirects(client, user):
    client.post(
        "/auth/login",
        data={"identifier": "testuser", "password": "secret123"},
        follow_redirects=False,
    )
    response = client.get("/auth/login", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_logout(client, user):
    client.post(
        "/auth/login",
        data={"identifier": "testuser", "password": "secret123"},
        follow_redirects=False,
    )
    response = client.post("/auth/logout", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/"

    response = client.get("/training", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/auth/login"


def test_protected_pages_redirect_guest(client):
    for path in ("/training", "/logbook"):
        response = client.get(path, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/auth/login"


def test_inactive_user_cannot_login(client, db_session, user):
    user.is_active = False
    db_session.commit()

    response = client.post(
        "/auth/login",
        data={"identifier": "testuser", "password": "secret123"},
        follow_redirects=False,
    )
    assert response.status_code == 403
    assert "Аккаунт отключён" in response.text