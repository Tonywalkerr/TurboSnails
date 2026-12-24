import re

from pydantic import (
    BaseModel,
    EmailStr,
    ValidationError,
    ValidationInfo,
    field_validator,
)

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,50}$")

# создаем форму регистрации через pydantic BaseModel(тело запроса)
class RegisterForm(BaseModel):
    username: str
    email: EmailStr
    password: str
    password_confirm: str

    @field_validator("username", "email", mode="before")
    @classmethod
    def strip_values(cls, value: object) -> object:
        """обрезаем пробелы до валидации"""
        return value.strip() if isinstance(value, str) else value

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        """Валидация юзернейма"""
        if not USERNAME_RE.fullmatch(value):
            raise ValueError("Только латиница, цифры и _, от 3 до 50 символов")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Валидация пароля"""
        if len(value) < 8:
            raise ValueError("Пароль должен быть не короче 8 символов")
        if len(value) > 128:
            raise ValueError("Пароль слишком длинный")
        return value

    @field_validator("password_confirm")
    @classmethod
    def password_match(cls, value: str, info: ValidationInfo) -> str:
        """Проверка совпадения пароля"""
        if "password" in info.data and info.data["password"] != value:
            raise ValueError("Пароли не совпадают")
        return value

#создаем форму входа(login) с помощью тела запроса(pydantic)
class LoginForm(BaseModel):
    identifier: str
    password: str

    @field_validator("identifier", mode="before")
    @classmethod
    def strip_identifier(cls, value: object) -> object:
        """убираем пробелы по краям у username/email"""
        return value.strip() if isinstance(value, str) else value

    @field_validator("identifier")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        if not value:
            raise ValueError("Введите username или email")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not value:
            raise ValueError("Введите пароль")
        return value

# Форма страницы News
class NewsForm(BaseModel):
    title: str
    content: str

    @field_validator("title", "content", mode="before")
    @classmethod
    def strip_values(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value
    
    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        if len(value) < 3:
            raise ValueError("Заголовок должен быть не короче 3 символов")
        if len(value) > 200:
            raise ValueError("Заголовок слишком длинный (максимум 200 символов)")
        return value


    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if len(value) < 10:
            raise ValueError("Текст новости должен быть не короче 10 символов")
        if len(value) > 10_000:
            raise ValueError("Текст новости слишком длинный (максимум 10000 символов)")
        return value


def collect_errors(exc: ValidationError) -> dict[str, str]:
    """Превращает ошибки Pydantic в словарь {поле: сообщение}"""
    errors: dict[str, str] = {}
    for error in exc.errors():
        field = str(error["loc"][0]) if error["loc"] else "__all__"
        message = error["msg"].removeprefix("Value error, ")
        errors.setdefault(field, message)
    return errors

    