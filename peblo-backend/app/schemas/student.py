from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class StudentResponseBase(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str
    time_taken_seconds: Optional[int] = None
    difficulty_at_attempt: str

class StudentResponseCreate(StudentResponseBase):
    response_id: str
    is_correct: bool

class StudentProfileBase(BaseModel):
    student_id: str
    current_difficulty: str = "medium"
    total_questions_attempted: int = 0
    correct_answers: int = 0
    accuracy_rate: float = 0.0

class StudentProfileResponse(StudentProfileBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
