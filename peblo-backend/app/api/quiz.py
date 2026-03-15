from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models.quiz import QuizQuestion
from ..models.content import ContentChunk
from ..models.source import Source
from ..schemas.quiz import QuizQuestionResponse, QuizFilter, QuizQuestionCreate
from ..services.quiz_generator import QuizGenerator

router = APIRouter(prefix="/quiz", tags=["quiz"])

# Quiz generator instance
quiz_generator = QuizGenerator()

@router.post("/generate")
def generate_quiz(
    source_id: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: str = "medium",
    questions_per_chunk: int = 2,
    db: Session = Depends(get_db)
):
    """Generate quiz questions from content"""
    
    try:
        # Get content chunks
        query = db.query(ContentChunk).join(Source)
        
        if source_id:
            query = query.filter(ContentChunk.source_id == source_id)
        if topic:
            query = query.filter(Source.topic.ilike(f"%{topic}%"))
        
        content_chunks = query.all()
        
        if not content_chunks:
            raise HTTPException(status_code=404, detail="No content found for the specified criteria")
        
        # Generate quiz questions
        questions_data = quiz_generator.generate_quiz_for_topic(
            content_chunks=content_chunks,
            difficulty=difficulty,
            questions_per_chunk=questions_per_chunk
        )
        
        # Create quiz question objects
        quiz_questions = quiz_generator.create_quiz_question_objects(questions_data)
        
        # Save to database
        for question in quiz_questions:
            db.add(question)
        
        db.commit()
        
        return {
            "message": f"Generated {len(quiz_questions)} quiz questions",
            "questions": [QuizQuestionResponse.from_orm(q) for q in quiz_questions]
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error generating quiz: {str(e)}")

@router.get("/", response_model=List[QuizQuestionResponse])
def get_quiz_questions(
    topic: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    question_type: Optional[str] = Query(None),
    grade: Optional[int] = Query(None),
    subject: Optional[str] = Query(None),
    limit: int = Query(10, le=100),
    db: Session = Depends(get_db)
):
    """Get quiz questions with optional filters"""
    
    query = db.query(QuizQuestion).join(ContentChunk).join(Source)
    
    if topic:
        query = query.filter(Source.topic.ilike(f"%{topic}%"))
    if difficulty:
        query = query.filter(QuizQuestion.difficulty == difficulty)
    if question_type:
        query = query.filter(QuizQuestion.question_type == question_type)
    if grade:
        query = query.filter(Source.grade == grade)
    if subject:
        query = query.filter(Source.subject.ilike(f"%{subject}%"))
    
    questions = query.limit(limit).all()
    return questions

@router.get("/{question_id}", response_model=QuizQuestionResponse)
def get_quiz_question(question_id: str, db: Session = Depends(get_db)):
    """Get a specific quiz question"""
    question = db.query(QuizQuestion).filter(QuizQuestion.question_id == question_id).first()
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return question

@router.delete("/{question_id}")
def delete_quiz_question(question_id: str, db: Session = Depends(get_db)):
    """Delete a quiz question"""
    question = db.query(QuizQuestion).filter(QuizQuestion.question_id == question_id).first()
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    db.delete(question)
    db.commit()
    
    return {"message": "Question deleted successfully"}

@router.get("/stats/summary")
def get_quiz_stats(db: Session = Depends(get_db)):
    """Get quiz statistics"""
    
    total_questions = db.query(QuizQuestion).count()
    
    # Questions by difficulty
    easy_count = db.query(QuizQuestion).filter(QuizQuestion.difficulty == "easy").count()
    medium_count = db.query(QuizQuestion).filter(QuizQuestion.difficulty == "medium").count()
    hard_count = db.query(QuizQuestion).filter(QuizQuestion.difficulty == "hard").count()
    
    # Questions by type
    mcq_count = db.query(QuizQuestion).filter(QuizQuestion.question_type == "MCQ").count()
    tf_count = db.query(QuizQuestion).filter(QuizQuestion.question_type == "TRUE_FALSE").count()
    fill_count = db.query(QuizQuestion).filter(QuizQuestion.question_type == "FILL_BLANK").count()
    
    return {
        "total_questions": total_questions,
        "by_difficulty": {
            "easy": easy_count,
            "medium": medium_count,
            "hard": hard_count
        },
        "by_type": {
            "MCQ": mcq_count,
            "TRUE_FALSE": tf_count,
            "FILL_BLANK": fill_count
        }
    }
