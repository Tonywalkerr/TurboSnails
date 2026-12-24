from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# адрес БД, проставляем от корня проекта
DATABASE_URL = "sqlite:///./app.db"

# определяем движок ДБ
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=True
)

# Экземпляр(объект) импортированного класса, sessionmaker — фабрика сессий. SessionLocal() создаёт новую сессию.
SessionLocal = sessionmaker(bind=engine, autoflush=False)

# Создаем базовый класс наследующий DeclarativeBase
class Base(DeclarativeBase):
    """Базовый класс для всех моделей. 
    Когда ты пишешь class User(Base), SQLAlchemy автоматически регистрирует таблицу users в Base.metadata — внутреннем реестре таблиц. 
    Потом Base.metadata.create_all() проходит по реестру и создаёт всё, чего ещё нет."""


# Функция генератор Сессий
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
