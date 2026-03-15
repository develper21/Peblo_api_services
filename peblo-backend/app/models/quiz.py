from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(String(50), unique=True, index=True, nullable=False)
    chunk_id = Column(String(50), ForeignKey("content_chunks.chunk_id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(20), nullable=False)  # MCQ, TRUE_FALSE, FILL_BLANK
    options = Column(JSON)  # For MCQ questions
    correct_answer = Column(String(500), nullable=False)
    difficulty = Column(String(20), nullable=False)  # easy, medium, hard
    explanation = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    content_chunk = relationship("ContentChunk", back_populates="quiz_questions")
    student_responses = relationship("StudentResponse", back_populates="question")
