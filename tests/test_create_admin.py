import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.create_admin import create_admin
from app.models import User


def test_create_admin(db_session):
    user = create_admin(db_session, "root", "root@example.com", "secret123")

    assert user.role == "admin"
    assert user.is_admin is True
    assert user.password_hash.startswith("$argon2id$")
    assert db_session.scalar(select(User).where(User.username == "root")) is not None

def test_create_admin_duplicate(db_session, user):
    with pytest.raises(ValueError, match="уже существует"):
        create_admin(db_session, "testuser", "new@example.com", "secret123")

def test_create_admin_ivalid_data(db_session):
    with pytest.raises(ValidationError):
        create_admin(db_session, "x", "not-an-adress", "secret123")
