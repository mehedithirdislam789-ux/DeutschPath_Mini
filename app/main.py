
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, engine
from app.routers import vocabulary, quiz, progress

import app.models


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="DeutschPath Mini",
    description="Personal German vocabulary learning application",
    version="1.0.0",
)

# Create database tables if they do not already exist.
Base.metadata.create_all(bind=engine)

# Serve CSS and JavaScript files.
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)

# Configure HTML templates.
templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)

# Register API routers.
app.include_router(vocabulary.router)
app.include_router(quiz.router)
app.include_router(progress.router)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
