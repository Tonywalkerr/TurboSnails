import argparse
import getpass
import sys
from collections.abc import Sequence

from pydantic import ValidationError
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import SessionLocal, init_db
from app.models import ROLE_ADMIN, User
from app. schemas import RegisterForm, collect_errors
from app.security import hash_password


def create_admin(db: Session, username: str, email: str, password: str) -> User:
    """Создает администратора переиспользуя валидацию формы регистрации"""
    data = RegisterForm(
        username=username, 
        email=email, 
        password=password, 
        password_confirm=password
    )
    email_normalized = data.email.lower()

    existing = db.scalar(
        select(User).where(
            or_(User.username == data.username, User.email == email_normalized)
        )
    )
    if existing is not None:
        raise ValueError("Пользователь с таким username и email уже существует")

    user = User(
        username=data.username, 
        email=email_normalized, 
        password_hash=hash_password(data.password), 
        role=ROLE_ADMIN, 
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Username или email уже заняты") from exc
    db.refresh(user)
    return user

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Создать администратора TurboSnails")
    parser.add_argument("--username", required=True, help="Username администратора")
    parser.add_argument("--email", required=True, help="E-mail администратора")
    args = parser.parse_args(argv)

    password = getpass.getpass("Пароль: ")
    password_confirm = getpass.getpass("Повторите пароль: ")
    if password != password_confirm:
        print("Ошибка: пароли не совпадают", file=sys.stderr)
        return 1

    init_db()
    with SessionLocal() as db:
        try:
            user = create_admin(db, args.username, args.email, password)
        except ValidationError as exc:
            for field, message in collect_errors(exc).items():
                print(f"Ошибка ({field}): {message}", file=sys.stderr)
            return 1
        except ValueError as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            return 1

        print(f"Администратор создан: {user.username} <{user.email}>")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

