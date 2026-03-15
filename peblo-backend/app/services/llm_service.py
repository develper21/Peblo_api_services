import openai
import json
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        openai.api_key = os.getenv("OPENAI_API_KEY")
        if not openai.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    def generate_quiz_questions(self, content_chunk: str, chunk_id: str, 
                              difficulty: str = "medium", num_questions: int = 3) -> List[Dict[str, Any]]:
        """Generate quiz questions from content chunk using OpenAI"""
        
        prompt = f"""
        You are an educational content expert. Generate {num_questions} quiz questions from the following content.
        
        Content: {content_chunk}
        Difficulty Level: {difficulty}
        
        Generate a mix of:
        1. Multiple Choice Questions (MCQ)
        2. True/False Questions  
        3. Fill in the blank questions
        
        For each question, provide:
        - question_text: The question
        - question_type: MCQ, TRUE_FALSE, or FILL_BLANK
        - options: List of options (only for MCQ)
        - correct_answer: The correct answer
        - difficulty: {difficulty}
        - explanation: Brief explanation of the answer
        
        Return the response in this JSON format:
        {{
            "questions": [
                {{
                    "question_id": "Q_{chunk_id}_{number}",
                    "chunk_id": "{chunk_id}",
                    "question_text": "...",
                    "question_type": "MCQ",
                    "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
                    "correct_answer": "Option 2",
                    "difficulty": "{difficulty}",
                    "explanation": "..."
                }}
            ]
        }}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert educational content creator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get("questions", [])
            
        except Exception as e:
            print(f"Error generating questions: {str(e)}")
            return []
    
    def validate_question_quality(self, question: Dict[str, Any]) -> bool:
        """Basic validation of generated question quality"""
        required_fields = ["question_text", "question_type", "correct_answer", "difficulty"]
        
        for field in required_fields:
            if field not in question or not question[field]:
                return False
        
        # Validate question type
        valid_types = ["MCQ", "TRUE_FALSE", "FILL_BLANK"]
        if question["question_type"] not in valid_types:
            return False
        
        # Validate MCQ has options
        if question["question_type"] == "MCQ" and (not question.get("options") or len(question["options"]) < 2):
            return False
        
        return True
