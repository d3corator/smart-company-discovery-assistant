from typing import Optional
import asyncpg
from app.models import QAPair, ListQAPairsParams, ListQAPairsResult, QAPairCreate, QAPairUpdate

async def create_qa_pair(conn: asyncpg.Connection, qa: QAPairCreate) -> QAPair:
    """Create a new Q&A pair."""
    query = """
        INSERT INTO qa_pairs (question, answer)
        VALUES ($1, $2)
        RETURNING id, question, answer, created_at, updated_at
    """
    row = await conn.fetchrow(query, qa.question, qa.answer)
    return QAPair(
        id=row['id'],
        question=row['question'],
        answer=row['answer'],
        created_at=row['created_at'],
        updated_at=row['updated_at']
    )

async def get_qa_pair(conn: asyncpg.Connection, qa_id: int) -> Optional[QAPair]:
    """Get a Q&A pair by ID."""
    query = """
        SELECT id, question, answer, created_at, updated_at
        FROM qa_pairs
        WHERE id = $1
    """
    row = await conn.fetchrow(query, qa_id)
    if not row:
        return None
    return QAPair(
        id=row['id'],
        question=row['question'],
        answer=row['answer'],
        created_at=row['created_at'],
        updated_at=row['updated_at']
    )

async def update_qa_pair(conn: asyncpg.Connection, qa_id: int, qa: QAPairUpdate) -> Optional[QAPair]:
    """Update a Q&A pair."""
    query = """
        UPDATE qa_pairs
        SET question = $1, answer = $2
        WHERE id = $3
        RETURNING id, question, answer, created_at, updated_at
    """
    row = await conn.fetchrow(query, qa.question, qa.answer, qa_id)
    if not row:
        return None
    return QAPair(
        id=row['id'],
        question=row['question'],
        answer=row['answer'],
        created_at=row['created_at'],
        updated_at=row['updated_at']
    )

async def delete_qa_pair(conn: asyncpg.Connection, qa_id: int) -> bool:
    """Delete a Q&A pair."""
    query = "DELETE FROM qa_pairs WHERE id = $1"
    result = await conn.execute(query, qa_id)
    return result == "DELETE 1"

async def list_qa_pairs(conn: asyncpg.Connection, params: ListQAPairsParams) -> ListQAPairsResult:
    """List Q&A pairs with pagination, sorting, and search."""
    if params.page < 1:
        params.page = 1
    if params.page_size < 1:
        params.page_size = 20
    if params.order not in ["asc", "desc"]:
        params.order = "desc"
    
    # Validate sort column
    allowed_sorts = {"id", "question", "answer", "created_at", "updated_at"}
    if params.sort_by not in allowed_sorts:
        params.sort_by = "created_at"
    
    offset = (params.page - 1) * params.page_size
    
    # Build WHERE clause for search
    where_clause = "1=1"
    args = []
    arg_num = 1
    
    if params.search:
        where_clause += f" AND (question ILIKE ${arg_num} OR answer ILIKE ${arg_num})"
        args.append(f"%{params.search}%")
        arg_num += 1
    
    # Count total records
    count_query = f"SELECT COUNT(*) FROM qa_pairs WHERE {where_clause}"
    total = await conn.fetchval(count_query, *args)
    
    # Calculate total pages
    pages = (total + params.page_size - 1) // params.page_size if total > 0 else 0
    
    # Fetch paginated results
    query = f"""
        SELECT id, question, answer, created_at, updated_at
        FROM qa_pairs
        WHERE {where_clause}
        ORDER BY {params.sort_by} {params.order.upper()}
        LIMIT ${arg_num} OFFSET ${arg_num + 1}
    """
    args.extend([params.page_size, offset])
    
    rows = await conn.fetch(query, *args)
    
    qa_pairs = [
        QAPair(
            id=row['id'],
            question=row['question'],
            answer=row['answer'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
        for row in rows
    ]
    
    return ListQAPairsResult(
        qa_pairs=qa_pairs,
        total=total,
        page=params.page,
        pages=pages
    )

