from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ContentChunkBase(BaseModel):
    chunk_id: str
    source_id: str
    chunk_text: str
    chunk_order: int
    word_count: int

class ContentChunkCreate(ContentChunkBase):
    pass

class ContentChunkResponse(ContentChunkBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
