from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schemas import RegisterForm
from app.security import hash_password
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
):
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
        errors["email"] = "Этот e-mail уже зарегестрирован"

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
