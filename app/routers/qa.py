from fastapi import APIRouter, Request, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import asyncpg
from typing import Optional
import asyncio
import httpx

from app.database import get_db
from app.db_operations import (
    create_qa_pair, get_qa_pair, update_qa_pair, 
    delete_qa_pair, list_qa_pairs
)
from app.models import QAPairCreate, QAPairUpdate, ListQAPairsParams, ListQAPairsResult
from app.config import settings

router = APIRouter(prefix="/qa", tags=["qa"])
templates = Jinja2Templates(directory="web/templates")

async def generate_embedding_async(qa_id: int, question: str):
    """Generate embedding asynchronously (fire and forget)."""
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{settings.flask_service_url}/generate-embedding",
                json={"id": qa_id, "question": question}
            )
            if response.status_code != 200:
                print(f"Error generating embedding for Q&A {qa_id}: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error generating embedding for Q&A {qa_id}: {e}")

@router.get("/", response_class=HTMLResponse)
async def list_qa_pairs_page(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1),
    sort: str = Query("created_at"),
    order: str = Query("desc"),
    search: Optional[str] = Query(None),
    db: asyncpg.Connection = Depends(get_db)
):
    """List Q&A pairs page or JSON API."""
    params = ListQAPairsParams(
        page=page,
        page_size=limit,
        sort_by=sort,
        order=order,
        search=search
    )
    result = await list_qa_pairs(db, params)
    
    # Check if JSON is requested
    accept = request.headers.get("Accept", "")
    if "application/json" in accept:
        return JSONResponse(content=result.model_dump())
    
    # Return HTML template
    return templates.TemplateResponse(
        "qa_list.html",
        {
            "request": request,
            "QAPairs": result.qa_pairs,
            "Total": result.total,
            "Page": result.page,
            "Pages": result.pages,
            "SortBy": sort,
            "Order": order,
            "Search": search or "",
        }
    )

@router.get("/api/list", response_model=ListQAPairsResult)
async def list_qa_pairs_api(
    page: int = Query(1, ge=1),
    limit: int = Query(1000, ge=1),
    sort: str = Query("created_at"),
    order: str = Query("desc"),
    search: Optional[str] = Query(None),
    db: asyncpg.Connection = Depends(get_db)
):
    """API endpoint to list Q&A pairs as JSON."""
    params = ListQAPairsParams(
        page=page,
        page_size=limit,
        sort_by=sort,
        order=order,
        search=search
    )
    result = await list_qa_pairs(db, params)
    return result

@router.post("/", response_model=dict)
async def create_qa_pair_api(
    qa: QAPairCreate,
    db: asyncpg.Connection = Depends(get_db)
):
    """Create a new Q&A pair."""
    created = await create_qa_pair(db, qa)
    
    # Generate embedding asynchronously
    asyncio.create_task(generate_embedding_async(created.id, created.question))
    
    return created.model_dump()

@router.get("/{qa_id}", response_class=HTMLResponse)
async def get_qa_pair_page(
    request: Request,
    qa_id: int,
    db: asyncpg.Connection = Depends(get_db)
):
    """Get Q&A pair page (for editing)."""
    qa = await get_qa_pair(db, qa_id)
    if not qa:
        raise HTTPException(status_code=404, detail="Q&A pair not found")
    
    # Check if JSON is requested
    accept = request.headers.get("Accept", "")
    if "application/json" in accept:
        return JSONResponse(content=qa.model_dump())
    
    return templates.TemplateResponse(
        "qa_form.html",
        {
            "request": request,
            "Action": "edit",
            "QAPair": qa,
        }
    )

@router.put("/{qa_id}", response_model=dict)
async def update_qa_pair_api(
    qa_id: int,
    qa: QAPairUpdate,
    db: asyncpg.Connection = Depends(get_db)
):
    """Update a Q&A pair."""
    updated = await update_qa_pair(db, qa_id, qa)
    if not updated:
        raise HTTPException(status_code=404, detail="Q&A pair not found")
    
    # Generate embedding asynchronously
    asyncio.create_task(generate_embedding_async(updated.id, updated.question))
    
    return updated.model_dump()

@router.delete("/{qa_id}", response_model=dict)
async def delete_qa_pair_api(
    qa_id: int,
    db: asyncpg.Connection = Depends(get_db)
):
    """Delete a Q&A pair."""
    success = await delete_qa_pair(db, qa_id)
    if not success:
        raise HTTPException(status_code=404, detail="Q&A pair not found")
    
    return {"message": "Q&A pair deleted successfully", "id": qa_id}

