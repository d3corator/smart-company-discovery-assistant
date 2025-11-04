from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import httpx

from app.models import AskRequest, AskResponse
from app.config import settings

router = APIRouter(prefix="/ask", tags=["ask"])
templates = Jinja2Templates(directory="web/templates")

@router.get("/", response_class=HTMLResponse)
async def ask_page(request: Request):
    """Ask question page."""
    return templates.TemplateResponse("ask.html", {"request": request})

async def ask_question_handler(ask_req: AskRequest):
    """Ask a question and get AI-powered answer."""
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{settings.flask_service_url}/generate-answer",
                json={"question": ask_req.question}
            )
            response.raise_for_status()
            data = response.json()
            
            return AskResponse(
                answer=data.get("answer", ""),
                status=data.get("status", 200)
            )
    except httpx.HTTPStatusError as e:
        error_data = e.response.json() if e.response.content else {}
        raise HTTPException(
            status_code=e.response.status_code,
            detail=error_data.get("error", "Failed to generate answer")
        )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Network error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

