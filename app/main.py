from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from app.routers import auth
from app.templating import templates

app = FastAPI()
app.include_router(auth.router)



@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="Index.html",
        context={"name": "Антон"}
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
async def training_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="training.html",
        context={}
    )

@app.get("/logbook", response_class=HTMLResponse)
async def logbook_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="logbook.html",
        context={}
    )