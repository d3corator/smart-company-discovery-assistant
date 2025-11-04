from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class QAPairBase(BaseModel):
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)

class QAPairCreate(QAPairBase):
    pass

class QAPairUpdate(QAPairBase):
    pass

class QAPair(QAPairBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ListQAPairsParams(BaseModel):
    page: int = 1
    page_size: int = 20
    sort_by: str = "created_at"
    order: str = "desc"
    search: Optional[str] = None

class ListQAPairsResult(BaseModel):
    qa_pairs: list[QAPair]
    total: int
    page: int
    pages: int

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)

class AskResponse(BaseModel):
    answer: str
    status: int

