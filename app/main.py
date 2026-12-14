from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.dependencies import CurrentUser, LoginRequired, RequiredUser
from app.routers import auth
from app.templating import templates

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie=settings.session_cookies,
    max_age=settings.session_max_age,
    same_site="lax",
    https_only=settings.session_https_only,
)

app.include_router(auth.router)


@app.exception_handler(LoginRequired)
async def login_required_handler(request: Request, _exc: LoginRequired):
    return RedirectResponse("/auth/login", status_code=303)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, current_user: CurrentUser):
    return templates.TemplateResponse(
        request=request,
        name="Index.html",
        context={"name": "Антон", "current_user": current_user},
    )

@app.get("/news", response_class=HTMLResponse)
async def news_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="news.html",
        context={}
    )

@app.get("/blogs", response_class=HTMLResponse)
async def blog_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="blogs.html",
        context={}
    )

@app.get("/training", response_class=HTMLResponse)
async def training_page(request: Request, current_user: RequiredUser):
    return templates.TemplateResponse(
        request=request,
        name="training.html",
        context={"current_user": current_user}
    )

@app.get("/logbook", response_class=HTMLResponse)
async def logbook_page(request: Request, current_user: RequiredUser):
    return templates.TemplateResponse(
        request=request,
        name="logbook.html",
        context={"current_user": current_user}
    )