from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class SourceBase(BaseModel):
    source_id: str
    filename: str
    grade: int
    subject: str
    topic: str
    file_path: str

class SourceCreate(SourceBase):
    pass

class SourceResponse(SourceBase):
    id: int
    processed_at: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
