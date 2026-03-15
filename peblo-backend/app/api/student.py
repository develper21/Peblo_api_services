from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid

from ..database import get_db
from ..models.student import StudentProfile, StudentResponse
from ..models.quiz import QuizQuestion
from ..schemas.student import StudentResponseCreate, StudentProfileResponse
from ..services.adaptive_engine import AdaptiveEngine

router = APIRouter(prefix="/student", tags=["student"])

# Adaptive engine instance
adaptive_engine = AdaptiveEngine()

@router.post("/submit-answer")
def submit_answer(
    student_id: str,
    question_id: str,
    selected_answer: str,
    time_taken_seconds: int = None,
    db: Session = Depends(get_db)
):
    """Submit student answer and update profile"""
    
    # Get the question
    question = db.query(QuizQuestion).filter(QuizQuestion.question_id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Check if answer is correct
    is_correct = selected_answer.strip().lower() == question.correct_answer.strip().lower()
    
    # Get or create student profile
    student_profile = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
    if not student_profile:
        student_profile = StudentProfile(
            student_id=student_id,
            current_difficulty="medium"
        )
        db.add(student_profile)
        db.commit()
        db.refresh(student_profile)
    
    # Create student response
    response_data = StudentResponseCreate(
        response_id=f"R_{uuid.uuid4().hex[:8].upper()}",
        student_id=student_id,
        question_id=question_id,
        selected_answer=selected_answer,
        is_correct=is_correct,
        time_taken_seconds=time_taken_seconds,
        difficulty_at_attempt=student_profile.current_difficulty
    )
    
    student_response = StudentResponse(**response_data.dict())
    db.add(student_response)
    
    # Update student profile with adaptive difficulty
    updated_profile = adaptive_engine.update_student_profile(student_profile, student_response)
    
    db.commit()
    db.refresh(updated_profile)
    
    return {
        "message": "Answer submitted successfully",
        "is_correct": is_correct,
        "correct_answer": question.correct_answer,
        "explanation": question.explanation,
        "updated_difficulty": updated_profile.current_difficulty,
        "accuracy": updated_profile.accuracy_rate
    }

@router.get("/{student_id}/profile", response_model=StudentProfileResponse)
def get_student_profile(student_id: str, db: Session = Depends(get_db)):
    """Get student profile"""
    profile = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found")
    
    return profile

@router.get("/{student_id}/responses")
def get_student_responses(student_id: str, limit: int = 50, db: Session = Depends(get_db)):
    """Get student's response history"""
    responses = db.query(StudentResponse).filter(
        StudentResponse.student_id == student_id
    ).order_by(StudentResponse.created_at.desc()).limit(limit).all()
    
    return responses

@router.get("/{student_id}/recommended-quiz")
def get_recommended_quiz(
    student_id: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """Get recommended quiz questions for student based on their current difficulty"""
    
    # Get student profile
    student_profile = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
    if not student_profile:
        # Create new profile with default difficulty
        student_profile = StudentProfile(
            student_id=student_id,
            current_difficulty="medium"
        )
        db.add(student_profile)
        db.commit()
    
    # Get recommended difficulty
    recommended_difficulty = adaptive_engine.get_recommended_difficulty(student_profile)
    
    # Get questions at recommended difficulty that student hasn't answered
    answered_question_ids = db.query(StudentResponse.question_id).filter(
        StudentResponse.student_id == student_id
    ).subquery()
    
    questions = db.query(QuizQuestion).filter(
        QuizQuestion.difficulty == recommended_difficulty,
        ~QuizQuestion.question_id.in_(answered_question_ids)
    ).limit(limit).all()
    
    return {
        "recommended_difficulty": recommended_difficulty,
        "questions": questions,
        "student_accuracy": student_profile.accuracy_rate
    }

@router.get("/leaderboard")
def get_leaderboard(limit: int = 10, db: Session = Depends(get_db)):
    """Get student leaderboard based on accuracy"""
    students = db.query(StudentProfile).filter(
        StudentProfile.total_questions_attempted >= 5  # Only include students with at least 5 attempts
    ).order_by(StudentProfile.accuracy_rate.desc()).limit(limit).all()
    
    return [
        {
            "rank": i + 1,
            "student_id": student.student_id,
            "accuracy": student.accuracy_rate,
            "total_questions": student.total_questions_attempted,
            "current_difficulty": student.current_difficulty
        }
        for i, student in enumerate(students)
    ]
