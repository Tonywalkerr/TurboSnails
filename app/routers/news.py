from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.csrf import get_csrf_token, validate_csrf
from app.db import get_db
from app.dependencies import AdminUser, CurrentUser
from app.models import News
from app.schemas import NewsForm, collect_errors
from app.templating import templates

router = APIRouter(prefix="/news", tags=["news"])


class NewsNotFound(Exception):
    """Новость с указаным id не найдена"""

def render_create(
        request: Request, 
        *, 
        errors: dict[str, str] | None = None, 
        form: dict[str, str] | None = None, 
        status_code: int = 200, 
):
    return templates.TemplateResponse(
        request=request, 
        name="news_create.html", 
        context={
            "errors": errors or {}, 
            "form": form or {}, 
            "csrf_token": get_csrf_token(request),
        }, 
        status_code=status_code, 
    )

@router.get("", response_class=HTMLResponse)
def new_list(
    request: Request, 
    current_user: CurrentUser, 
    db: Annotated[Session, Depends(get_db)], 
):
    items = db.scalars(
        select(News).options(joinedload(News.author))
        .order_by(News.created_at.desc(), News.id.desc())
    ).all()
    return templates.TemplateResponse(
        request=request, 
        name="news.html", 
        context={
            "news_list": items, 
            "current_user": current_user, 
        }, 
    )

@router.get("/create", response_class=HTMLResponse)
def create_news_page(request: Request, admin: AdminUser):
    return render_create(request)

@router.post("/create", response_class=HTMLResponse)
def create_news(
    request: Request, 
    admin: AdminUser, 
    title: Annotated[str, Form()], 
    content: Annotated[str, Form()], 
    db: Annotated[Session, Depends(get_db)], 
    csrf_token: Annotated[str | None, Form()] = None, 
):
    validate_csrf(request, csrf_token)

    form = {"title": title.strip(), "content": content.strip()}

    try:
        data = NewsForm(title=title, content=content)
    except ValidationError as exc:
        return render_create(
            request=request, 
            errors=collect_errors(exc),
            form=form, 
            status_code=422, 
        )

    item = News(
        title=data.title, 
        content=data.content,
        author_id=admin.id,
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    return RedirectResponse(f"/news/{item.id}", status_code=303)

@router.get("/{news_id}", response_class=HTMLResponse)
def news_detail(
    request:Request, 
    news_id: int, 
    db: Annotated[Session, Depends(get_db)], 
):
    item = db.scalar(
        select(News)
        .options(joinedload(News.author))
        .where(News.id == news_id)
    )
    
    if item is None:
        raise NewsNotFound()

    return templates.TemplateResponse(
        request=request, 
        name="news_detail.html", 
        context ={"item": item}, 
    )
