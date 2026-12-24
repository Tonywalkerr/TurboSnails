def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200

def test_register_page(client):
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert "Регистрация" in response.text


def test_register_password_mismatch(client, csrf_token):
    token = csrf_token("/auth/register")
    response = client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "secret123",
            "password_confirm": "different",
            "csrf_token": token, 
        },
    )
    assert response.status_code == 422
    assert "Пароли не совпадают" in response.text