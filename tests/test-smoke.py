from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_home_page():
    response = client.get("/")
    assert response.status_code == 200

def test_register_page():
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert "Регистрация" in response.text


def test_register_password_mismatch():
    response = client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "secret123",
            "password_confirm": "different",
        },
    )
    assert response.status_code == 422
    assert "Пароли не совпадают" in response.text