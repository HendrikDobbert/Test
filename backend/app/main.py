from fastapi import FastAPI
from .database import engine
from . import models
from .routers import articles, editors, events, analysis, auth

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="KI-gestütztes Republishing-Tool API",
    description="API for the AI-powered republishing tool.",
    version="0.1.0",
)

app.include_router(articles.router)
app.include_router(editors.router)
app.include_router(events.router)
app.include_router(analysis.router)
app.include_router(auth.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Republishing Tool API"}
