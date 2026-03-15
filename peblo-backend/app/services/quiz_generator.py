from typing import List, Dict, Any
from .llm_service import LLMService
from ..models.content import ContentChunk
from ..models.quiz import QuizQuestion
import uuid

class QuizGenerator:
    def __init__(self):
        self.llm_service = LLMService()
    
    def generate_questions_for_chunk(self, content_chunk: ContentChunk, 
                                    difficulty: str = "medium", 
                                    num_questions: int = 3) -> List[Dict[str, Any]]:
        """Generate quiz questions for a specific content chunk"""
        
        questions_data = self.llm_service.generate_quiz_questions(
            content_chunk=content_chunk.chunk_text,
            chunk_id=content_chunk.chunk_id,
            difficulty=difficulty,
            num_questions=num_questions
        )
        
        # Validate and filter questions
        valid_questions = []
        for question_data in questions_data:
            if self.llm_service.validate_question_quality(question_data):
                valid_questions.append(question_data)
        
        return valid_questions
    
    def generate_quiz_for_topic(self, content_chunks: List[ContentChunk], 
                               difficulty: str = "medium",
                               questions_per_chunk: int = 2) -> List[Dict[str, Any]]:
        """Generate quiz questions for multiple content chunks"""
        
        all_questions = []
        
        for chunk in content_chunks:
            chunk_questions = self.generate_questions_for_chunk(
                content_chunk=chunk,
                difficulty=difficulty,
                num_questions=questions_per_chunk
            )
            all_questions.extend(chunk_questions)
        
        return all_questions
    
    def create_quiz_question_objects(self, questions_data: List[Dict[str, Any]]) -> List[QuizQuestion]:
        """Convert question data to QuizQuestion objects"""
        
        quiz_questions = []
        
        for question_data in questions_data:
            quiz_question = QuizQuestion(
                question_id=question_data["question_id"],
                chunk_id=question_data["chunk_id"],
                question_text=question_data["question_text"],
                question_type=question_data["question_type"],
                options=question_data.get("options"),
                correct_answer=question_data["correct_answer"],
                difficulty=question_data["difficulty"],
                explanation=question_data.get("explanation")
            )
            quiz_questions.append(quiz_question)
        
        return quiz_questions
