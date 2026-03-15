from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class QuizQuestionBase(BaseModel):
    question_id: str
    chunk_id: str
    question_text: str
    question_type: str  # MCQ, TRUE_FALSE, FILL_BLANK
    options: Optional[List[str]] = None
    correct_answer: str
    difficulty: str  # easy, medium, hard
    explanation: Optional[str] = None

class QuizQuestionCreate(QuizQuestionBase):
    pass

class QuizQuestionResponse(QuizQuestionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class QuizFilter(BaseModel):
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    question_type: Optional[str] = None
    grade: Optional[int] = None
    subject: Optional[str] = None
    limit: int = 10
