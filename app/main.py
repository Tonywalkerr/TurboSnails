from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.csrf import CsrfError, get_csrf_token
from app.dependencies import AdminRequired, CurrentUser, LoginRequired, RequiredUser
from app.routers import auth, news
from app.routers.news import NewsNotFound
from app.templating import templates

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie=settings.session_cookie,
    max_age=settings.session_max_age,
    same_site="lax",
    https_only=settings.session_https_only,
)

app.include_router(auth.router)
app.include_router(news.router)


@app.exception_handler(LoginRequired)
async def login_required_handler(request: Request, _exc: LoginRequired):
    return RedirectResponse("/auth/login", status_code=303)

@app.exception_handler(CsrfError)
async def csrf_error_handler(request: Request, _exc: CsrfError):
    return templates.TemplateResponse(
        request=request, 
        name="errors/403.html", 
        context={
            "message": "Форма устарела или запрос отклонен. Обновите страницу и попробуйте еще раз"
        }, 
        status_code=403,
    )

@app.exception_handler(AdminRequired)
async def admin_required_handler(request: Request, _exc: AdminRequired):
    return templates.TemplateResponse(
        request=request, 
        name="errors/403.html", 
        context={"message": "Недостаточно прав для выполнения этого действия"}, 
        status_code=403, 
    )

@app.exception_handler(NewsNotFound)
async def news_not_found_handler(request: Request, _exc: NewsNotFound):
    return templates.TemplateResponse(
        request=request, 
        name="errors/404.html", 
        context={"message": "Новость не найдена"}, 
        status_code=404, 
    )

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, current_user: CurrentUser):
    return templates.TemplateResponse(
        request=request,
        name="Index.html",
        context={
            "name": "Антон", 
            "current_user": current_user, 
            "csrf_token": get_csrf_token(request) if current_user is not None else None, 
        },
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