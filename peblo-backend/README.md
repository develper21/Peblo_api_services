# Peblo AI Backend Engineer Challenge

## Overview
This is a backend system for the Peblo AI Backend Engineer Challenge - a Mini Content Ingestion + Adaptive Quiz Engine that processes educational PDFs and generates interactive quizzes with adaptive difficulty.

## Features
- **PDF Content Ingestion**: Extract and structure text from educational PDFs
- **Intelligent Quiz Generation**: Use OpenAI GPT-4 to generate MCQ, True/False, and Fill-in-the-blank questions
- **Adaptive Difficulty**: Adjust quiz difficulty based on student performance
- **RESTful API**: Clean FastAPI endpoints for all operations
- **PostgreSQL Database**: Robust data storage with SQLAlchemy ORM

## Tech Stack
- **Backend**: Python 3.9+ with FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI/ML**: OpenAI GPT-4 for quiz generation
- **PDF Processing**: PyMuPDF (fitz)
- **Authentication**: Ready for future implementation

## Setup Instructions

### 1. Prerequisites
- Python 3.9+
- PostgreSQL 12+
- OpenAI API key

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd peblo-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
DATABASE_URL=postgresql://username:password@localhost:5432/peblo_db
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your_secret_key_here
```

### 4. Database Setup

```bash
# Create PostgreSQL database
createdb peblo_db

# Run database migrations (if using Alembic)
alembic upgrade head
```

### 5. Run the Application

```bash
# Development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Content Ingestion
- `POST /ingest/pdf` - Upload and process PDF files
- `GET /ingest/sources` - List all ingested sources
- `GET /ingest/sources/{source_id}/chunks` - Get content chunks for a source
- `GET /ingest/chunks` - Get all content chunks with filters

### Quiz Management
- `POST /quiz/generate` - Generate quiz questions from content
- `GET /quiz/` - Get quiz questions with filters
- `GET /quiz/{question_id}` - Get specific question
- `DELETE /quiz/{question_id}` - Delete a question
- `GET /quiz/stats/summary` - Get quiz statistics

### Student Interaction
- `POST /student/submit-answer` - Submit student answer
- `GET /student/{student_id}/profile` - Get student profile
- `GET /student/{student_id}/responses` - Get student response history
- `GET /student/{student_id}/recommended-quiz` - Get personalized quiz
- `GET /student/leaderboard` - Get student leaderboard

## Usage Examples

### 1. Ingest a PDF
```bash
curl -X POST "http://localhost:8000/ingest/pdf" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@example.pdf" \
  -F "grade=4" \
  -F "subject=English" \
  -F "topic=Grammar"
```

### 2. Generate Quiz Questions
```bash
curl -X POST "http://localhost:8000/quiz/generate?topic=Grammar&difficulty=medium"
```

### 3. Get Quiz Questions
```bash
curl "http://localhost:8000/quiz/?difficulty=medium&limit=5"
```

### 4. Submit Student Answer
```bash
curl -X POST "http://localhost:8000/student/submit-answer?student_id=S001&question_id=Q_001&selected_answer=Option B"
```

## Database Schema

### Tables
- **sources**: PDF metadata and information
- **content_chunks**: Extracted text chunks from PDFs
- **quiz_questions**: Generated quiz questions
- **student_profiles**: Student performance tracking
- **student_responses**: Student answer history

## Adaptive Difficulty Algorithm

The system uses a performance-based adaptive algorithm:
- **Correct Rate ≥ 70%**: Increase difficulty
- **Correct Rate ≤ 40%**: Decrease difficulty
- **Otherwise**: Maintain current difficulty

Difficulty levels: `easy` → `medium` → `hard`

## Testing

```bash
# Run tests (when implemented)
pytest

# Run with coverage
pytest --cov=app
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure
```
peblo-backend/
├── app/
│   ├── api/              # API routes
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── utils/            # Helper functions
│   ├── database.py       # Database configuration
│   └── main.py           # FastAPI application
├── pdfs/                 # Uploaded PDF files
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
└── README.md            # This file
```

## Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Don't commit secrets or API keys

## License

This project is for the Peblo AI Backend Engineer Challenge.

## Support

For issues or questions, please refer to the challenge documentation or create an issue in the repository.
