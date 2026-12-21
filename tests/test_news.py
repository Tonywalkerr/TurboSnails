from sqlalchemy import select

from app.models import News


def test_news_list_is_public(client, db_session, admin):
    db_session.add(
        News(
            title="Открытие сезона", 
            content="Скалодром ждет всех желающих", 
            author_id=admin.id, 
        )
    )
    db_session.commit()

    response = client.get("/news")
    assert response.status_code == 200
    assert "Открытие сезона" in response.text
    assert "admin" in response.text
    assert "Создать новость" not in response.text

def test_news_list_empty(client):
    response = client.get("/news")
    assert response.status_code == 200
    assert "Пока новостей нет" in response.text


def test_news_list_shows_create_link_for_admin(client, admin, login):
    login("admin")
    response = client.get("/news")
    assert response.status_code == 200
    assert "Создать новость" in response.text


def test_news_detail_is_public(client, db_session, admin):
    item = News(
        title="Новый маршрут",
        content="Мы открыли новый маршрут на скалодроме",
        author_id=admin.id,
    )
    db_session.add(item)
    db_session.commit()

    response = client.get(f"/news/{item.id}")
    assert response.status_code == 200
    assert "Новый маршрут" in response.text
    assert "Мы открыли новый маршрут на скалодроме" in response.text
    assert "admin" in response.text


def test_news_detail_not_found(client):
    response = client.get("/news/999")
    assert response.status_code == 404
    assert "Новость не найдена" in response.text


def test_create_news_page_requires_login(client):
    response = client.get("/news/create", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/auth/login"


def test_create_news_page_forbidden_for_regular_user(client, user, login):
    login("testuser")
    response = client.get("/news/create")
    assert response.status_code == 403
    assert "Недостаточно прав" in response.text


def test_admin_can_create_news(client, db_session, admin, login, csrf_token):
    login("admin")
    token = csrf_token("/news/create")

    response = client.post(
        "/news/create",
        data={
            "title": "  Первая новость  ",
            "content": "  Текст первой новости  ",
            "csrf_token": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    item = db_session.scalar(select(News).where(News.title == "Первая новость"))
    assert item is not None
    assert item.content == "Текст первой новости"
    assert item.author_id == admin.id
    assert response.headers["location"] == f"/news/{item.id}"

    detail = client.get(f"/news/{item.id}")
    assert detail.status_code == 200
    assert "Первая новость" in detail.text


def test_create_news_validation_errors(client, db_session, admin, login, csrf_token):
    login("admin")
    token = csrf_token("/news/create")

    response = client.post(
        "/news/create",
        data={
            "title": "ab",
            "content": "коротко",
            "csrf_token": token,
        },
    )
    assert response.status_code == 422
    assert "Заголовок должен быть не короче 3 символов" in response.text
    assert "Текст новости должен быть не короче 10 символов" in response.text
    assert 'value="ab"' in response.text
    assert db_session.scalar(select(News)) is None


def test_create_news_requires_csrf(client, db_session, admin, login):
    login("admin")
    response = client.post(
        "/news/create",
        data={
            "title": "Новая новость",
            "content": "Достаточно длинный текст новости",
        },
    )
    assert response.status_code == 403
    assert "Форма устарела" in response.text
    assert db_session.scalar(select(News)) is None


def test_regular_user_cannot_create_news(client, db_session, user, login, csrf_token):
    login("testuser")
    token = csrf_token("/")

    response = client.post(
        "/news/create",
        data={
            "title": "Новая новость",
            "content": "Достаточно длинный текст новости",
            "csrf_token": token,
        },
    )
    assert response.status_code == 403
    assert "Недостаточно прав" in response.text
    assert db_session.scalar(select(News)) is None


def test_guest_cannot_create_news(client, db_session):
    response = client.post(
        "/news/create",
        data={
            "title": "Новая новость",
            "content": "Достаточно длинный текст новости",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/auth/login"
    assert db_session.scalar(select(News)) is None