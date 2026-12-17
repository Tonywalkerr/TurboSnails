import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password


@pytest.fixture
def db_engine():
    """Отдельная БД на каждый тест"""
    engine = create_engine(
        "sqlite://", 
        connect_args={"check_same_thread": False}, 
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture
def db_session(db_engine):
    """Сессия, привязанная к созданой БД"""
    testing_session = sessionmaker(
        bind=db_engine, 
        autoflush=False, 
        expire_on_commit=False, 
    )
    with testing_session() as session:
        yield session

@pytest.fixture
def client(db_session):
    """TestClient у которого get_db возвращает тестовую сессию"""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()

@pytest.fixture
def user(db_session):
    """Готовый пользователь для тестов входа"""
    user = User(
        username="testuser", 
        email="test@example.com", 
        password_hash=hash_password("secret123") 
    )
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def csrf_token(client):
    """Достает токен со страницы на которой есть форма"""

    def get_token(path: str) -> str:
        response = client.get(path)
        assert response.status_code == 200
        match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
        assert match is not None, f"CSRF not found on {path}"
        return match.group(1)
    
    return get_token

@pytest.fixture
def admin(db_session):
    """Готовый администратор для тестов"""
    admin = User(
        username="admin", 
        email="admin@example.com", 
        password_hash=hash_password("secret123"), 
        role="admin", 
    )
    db_session.add(admin)
    db_session.commit()
    return admin

@pytest.fixture
def login(client, csrf_token):
    """логинит пользователя через форму входа"""

    def do_login(identifier: str, password: str = "secret123") -> None:
        token = csrf_token("/auth/login")
        response = client.post(
            "/auth/login", 
            data={"identifier": identifier, "password": password, "csrf_token": token}, 
            follow_redirects=False, 
        )

        assert response.status_code == 303

    return do_login