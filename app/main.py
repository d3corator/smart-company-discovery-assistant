from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.database import get_db, init_db
from app.routers import qa, ask
from app.config import settings

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    await init_db()
    yield
    # Shutdown: Cleanup if needed
    pass

app = FastAPI(
    title="Smart Company Discovery Assistant",
    description="Q&A knowledge base with AI-powered answers",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# Templates
templates = Jinja2Templates(directory="web/templates")

# Include routers
app.include_router(qa.router, tags=["qa"])
app.include_router(ask.router, tags=["ask"])

# Add /api/ask endpoint for frontend compatibility
@app.post("/api/ask")
async def ask_question_api(request: Request):
    """API endpoint for asking questions."""
    from app.routers.ask import ask_question_handler
    from app.models import AskRequest
    data = await request.json()
    ask_req = AskRequest(**data)
    result = await ask_question_handler(ask_req)
    return result.model_dump()

@app.get("/", response_class=RedirectResponse)
async def root():
    return RedirectResponse(url="/ask")

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8080")),
        reload=False
    )

