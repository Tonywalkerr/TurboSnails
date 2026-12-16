from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.csrf import get_csrf_token, validate_csrf
from app.db import get_db
from app.dependencies import CurrentUser
from app.models import User
from app.schemas import LoginForm, RegisterForm
from app.security import hash_password, verify_password
from app.templating import templates

router = APIRouter(prefix="/auth", tags=["auth"])


# Функция рендера страницы с ошибкой
def render_register(
        request: Request,
        *,
        errors: dict[str, str] | None = None,
        form: dict[str, str] | None = None, 
        status_code: int = 200,
        success: bool = False,
):
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={
            "errors": errors or {},
            "form": form or {},
            "success": success,
            "csrf_token": get_csrf_token(request), 
        },
        status_code=status_code,
    )

#Рендер входа
def render_login(
        request: Request, 
        *,
        errors: dict[str, str] | None = None, 
        form: dict[str, str] | None = None, 
        status_code: int = 200
):
    return templates.TemplateResponse(
        request=request, 
        name="auth/login.html", 
        context={
            "errors": errors or {}, 
            "form": form or {}, 
            "csrf_token": get_csrf_token(request), 
        }, 
        status_code=status_code,
    )

# Функция представления ошибки 
def collect_errors(exc: ValidationError) -> dict[str, str]:
    errors: dict[str, str] = {}
    for error in exc.errors():
        field = str(error["loc"][0]) if error["loc"] else "__all__"
        message = error["msg"].removeprefix("Value error, ")
        errors.setdefault(field, message)
    return errors


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, success: bool = False):
    return render_register(request, success=success)

@router.post("/register", response_class=HTMLResponse)
def register(
    request: Request,
    username: Annotated[str, Form()],
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
    password_confirm: Annotated[str, Form()],
    db: Annotated[Session, Depends(get_db)],
    csrf_token: Annotated[str | None, Form()] = None, 
):
    validate_csrf(request, csrf_token)
    
    
    form = {"username": username.strip(), "email": email.strip()}

    try:
        data = RegisterForm(
            username=username,
            email=email,
            password=password,
            password_confirm=password_confirm,
        )
    except ValidationError as exc:
        return render_register(
            request,
            errors=collect_errors(exc),
            form=form,
            status_code=422,
        )

    email_normalized = data.email.lower()
    errors: dict[str, str] = {}

    if db.scalar(select(User.id).where(User.username == data.username)) is not None:
        errors["username"] = "Такой username уже занят"

    if db.scalar(select(User.id).where(User.email == email_normalized)) is not None:
        errors["email"] = "Этот e-mail уже зарегистрирован"

    if errors:
        return render_register(request, errors=errors, form=form, status_code=422)

    user = User(
       username=data.username,
       email=email_normalized,
       password_hash=hash_password(data.password)
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return render_register(
            request,
            errors={"username": "Username или E-mail уже заняты"},
            form=form,
            status_code=422,
        )
    return RedirectResponse("/auth/register?success=1", status_code=303)

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, current_user: CurrentUser):
    if current_user is not None:
        return RedirectResponse("/", status_code=303)
    return render_login(request)

@router.post("/login", response_class=HTMLResponse)
def login(
    request: Request, 
    identifier: Annotated[str, Form()], 
    password: Annotated[str, Form()], 
    db: Annotated[Session, Depends(get_db)], 
    csrf_token: Annotated[str | None, Form()] = None, 
):
    validate_csrf(request, csrf_token)
    
    form = {"identifier": identifier.strip()}

    # пробуем вызвать шаблон входа и записать результат в переменную, при неудаче вызываем рендер 
    try:
        data = LoginForm(identifier=identifier, password=password)
    except ValidationError as exc:
        return render_login(
            request, 
            errors=collect_errors(exc), 
            form=form,
            status_code=422,
        ) 

    # подтягиваем пользователя из БД
    user = db.scalar(
        select(User).where(
            or_(
                User.username == data.identifier,
                User.email == data.identifier.lower()
            )
        )
    )

    # верификация имени или пароля, в случае фейла вызов рендера входа
    if user is None or not verify_password(data.password, user.password_hash):
        return render_login(
            request,
            errors={"__all__": "Неверный username/e-mail или пароль"},
            form=form,
            status_code=401,
        )

    # проверка активности пользователя
    if not user.is_active:
        return render_login(
            request,
            errors={"__all__": "Аккаунт отключён"},
            form=form,
            status_code=403,
        )

    request.session.clear()  #защищает от session fixation: старую сессию не переиспользуем.
    request.session["user_id"] = user.id

    return RedirectResponse("/", status_code=303)

@router.post("/logout")
def logout(
    request: Request, 
    csrf_token: Annotated[str | None, Form()] = None
):
    validate_csrf(request, csrf_token)
    request.session.clear()
    return RedirectResponse("/", status_code=303)
