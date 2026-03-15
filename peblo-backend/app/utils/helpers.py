import uuid
import re
from typing import Optional

def generate_unique_id(prefix: str = "ID") -> str:
    """Generate unique ID with prefix"""
    return f"{prefix}_{uuid.uuid4().hex[:8].upper()}"

def validate_pdf_file(filename: str) -> bool:
    """Validate if file is a PDF"""
    return filename.lower().endswith('.pdf')

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove page numbers and headers/footers
    text = re.sub(r'Page \d+ of \d+', '', text)
    text = re.sub(r'\d+\s*$', '', text, flags=re.MULTILINE)
    # Clean up special characters
    text = re.sub(r'[^\w\s\.\,\?\!\;\:\-\(\)]', ' ', text)
    return text.strip()

def calculate_reading_time(text: str, words_per_minute: int = 200) -> int:
    """Calculate estimated reading time in seconds"""
    word_count = len(text.split())
    minutes = word_count / words_per_minute
    return int(minutes * 60)

def sanitize_string(text: str, max_length: int = 255) -> str:
    """Sanitize string for database storage"""
    if not text:
        return ""
    # Remove potentially problematic characters
    text = re.sub(r'[<>"\']', '', text)
    # Truncate if too long
    return text[:max_length].strip()
