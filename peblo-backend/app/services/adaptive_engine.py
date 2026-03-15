from typing import Dict, Any
from ..models.student import StudentProfile, StudentResponse

class AdaptiveEngine:
    def __init__(self):
        self.difficulty_levels = ["easy", "medium", "hard"]
        self.correct_threshold = 0.7  # 70% correct to increase difficulty
        self.incorrect_threshold = 0.4  # 40% correct to decrease difficulty
    
    def calculate_student_performance(self, student_responses: list) -> Dict[str, Any]:
        """Calculate student performance metrics"""
        if not student_responses:
            return {"accuracy": 0.0, "total_questions": 0, "correct_answers": 0}
        
        total_questions = len(student_responses)
        correct_answers = sum(1 for response in student_responses if response.is_correct)
        accuracy = correct_answers / total_questions if total_questions > 0 else 0.0
        
        return {
            "accuracy": accuracy,
            "total_questions": total_questions,
            "correct_answers": correct_answers
        }
    
    def adjust_difficulty(self, student_profile: StudentProfile, 
                         new_response: StudentResponse) -> str:
        """Adjust difficulty based on student's latest response"""
        
        current_difficulty = student_profile.current_difficulty
        current_index = self.difficulty_levels.index(current_difficulty)
        
        # Get recent responses (last 5 questions)
        recent_responses = student_profile.responses[-5:] if student_profile.responses else [new_response]
        
        performance = self.calculate_student_performance(recent_responses)
        accuracy = performance["accuracy"]
        
        # Adjust difficulty based on performance
        if accuracy >= self.correct_threshold and current_index < len(self.difficulty_levels) - 1:
            # Increase difficulty
            new_difficulty = self.difficulty_levels[current_index + 1]
        elif accuracy <= self.incorrect_threshold and current_index > 0:
            # Decrease difficulty
            new_difficulty = self.difficulty_levels[current_index - 1]
        else:
            # Keep same difficulty
            new_difficulty = current_difficulty
        
        return new_difficulty
    
    def update_student_profile(self, student_profile: StudentProfile, 
                              new_response: StudentResponse) -> StudentProfile:
        """Update student profile with new response and adjusted difficulty"""
        
        # Update basic stats
        student_profile.total_questions_attempted += 1
        if new_response.is_correct:
            student_profile.correct_answers += 1
        
        # Calculate new accuracy rate
        if student_profile.total_questions_attempted > 0:
            student_profile.accuracy_rate = (
                student_profile.correct_answers / student_profile.total_questions_attempted
            )
        
        # Adjust difficulty if needed
        new_difficulty = self.adjust_difficulty(student_profile, new_response)
        student_profile.current_difficulty = new_difficulty
        
        return student_profile
    
    def get_recommended_difficulty(self, student_profile: StudentProfile) -> str:
        """Get recommended difficulty for next question"""
        return student_profile.current_difficulty
