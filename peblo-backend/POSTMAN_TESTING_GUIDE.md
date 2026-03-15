# Postman Testing Guide for Peblo Backend

## Setup
1. **Import Collection**: Download and import the Postman collection below
2. **Base URL**: `http://localhost:8000`
3. **Environment**: No special environment variables needed

## API Endpoints Testing

### 1. Health Check
```
GET http://localhost:8000/health
```
**Expected Response:**
```json
{
  "status": "healthy"
}
```

### 2. PDF Ingestion
```
POST http://localhost:8000/ingest/pdf
Content-Type: multipart/form-data
```

**Form Data:**
- `file`: [Select PDF file]
- `grade`: `4`
- `subject`: `English`
- `topic`: `Grammar`

**Expected Response:**
```json
{
  "id": 1,
  "source_id": "SRC_12345678",
  "filename": "peblo_pdf_grade4_english_grammar.pdf",
  "grade": 4,
  "subject": "English",
  "topic": "Grammar",
  "file_path": "pdfs/SRC_12345678_peblo_pdf_grade4_english_grammar.pdf",
  "processed_at": "2024-03-15T...",
  "created_at": "2024-03-15T..."
}
```

### 3. Get All Sources
```
GET http://localhost:8000/ingest/sources
```

### 4. Get Content Chunks
```
GET http://localhost:8000/ingest/sources/{source_id}/chunks
```

### 5. Generate Quiz Questions
```
POST http://localhost:8000/quiz/generate
```

**Query Parameters:**
- `source_id`: `SRC_12345678` (optional)
- `topic`: `Grammar` (optional)
- `difficulty`: `medium`
- `questions_per_chunk`: `2`

**Expected Response:**
```json
{
  "message": "Generated 6 quiz questions",
  "questions": [
    {
      "id": 1,
      "question_id": "Q_SRC_12345678_CH_001_1",
      "chunk_id": "SRC_12345678_CH_001",
      "question_text": "What is a noun?",
      "question_type": "MCQ",
      "options": ["A person", "A place", "A thing", "All of the above"],
      "correct_answer": "All of the above",
      "difficulty": "medium",
      "explanation": "A noun can be a person, place, or thing.",
      "created_at": "2024-03-15T..."
    }
  ]
}
```

### 6. Get Quiz Questions
```
GET http://localhost:8000/quiz/
```

**Query Parameters:**
- `difficulty`: `medium` (optional)
- `question_type`: `MCQ` (optional)
- `limit`: `5`

### 7. Submit Student Answer
```
POST http://localhost:8000/student/submit-answer
```

**Query Parameters:**
- `student_id`: `S001`
- `question_id`: `Q_SRC_12345678_CH_001_1`
- `selected_answer`: `All of the above`
- `time_taken_seconds`: `30` (optional)

**Expected Response:**
```json
{
  "message": "Answer submitted successfully",
  "is_correct": true,
  "correct_answer": "All of the above",
  "explanation": "A noun can be a person, place, or thing.",
  "updated_difficulty": "hard",
  "accuracy": 1.0
}
```

### 8. Get Student Profile
```
GET http://localhost:8000/student/S001/profile
```

### 9. Get Recommended Quiz
```
GET http://localhost:8000/student/S001/recommended-quiz
```

### 10. Get Quiz Statistics
```
GET http://localhost:8000/quiz/stats/summary
```

## Testing Flow

### Step 1: Upload PDF
1. Use the provided PDF files from Peblo
2. Upload each one with correct metadata (grade, subject, topic)

### Step 2: Generate Questions
1. Generate quiz questions from uploaded content
2. Verify different difficulty levels work

### Step 3: Test Student Interaction
1. Submit answers as different students
2. Check adaptive difficulty adjustment
3. Verify student profiles update correctly

### Step 4: Test Filtering
1. Test quiz filtering by difficulty, topic, grade
2. Verify statistics endpoints

## Postman Collection JSON

```json
{
  "info": {
    "name": "Peblo Backend API",
    "description": "Complete API testing collection for Peblo Backend"
  },
  "variable": [
    {
      "key": "baseUrl",
      "value": "http://localhost:8000"
    }
  ],
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/health",
          "host": ["{{baseUrl}}"],
          "path": ["health"]
        }
      }
    },
    {
      "name": "Upload PDF",
      "request": {
        "method": "POST",
        "header": [],
        "body": {
          "mode": "formdata",
          "formdata": [
            {
              "key": "file",
              "type": "file",
              "src": []
            },
            {
              "key": "grade",
              "value": "4",
              "type": "text"
            },
            {
              "key": "subject",
              "value": "English",
              "type": "text"
            },
            {
              "key": "topic",
              "value": "Grammar",
              "type": "text"
            }
          ]
        },
        "url": {
          "raw": "{{baseUrl}}/ingest/pdf",
          "host": ["{{baseUrl}}"],
          "path": ["ingest", "pdf"]
        }
      }
    },
    {
      "name": "Get Sources",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/ingest/sources",
          "host": ["{{baseUrl}}"],
          "path": ["ingest", "sources"]
        }
      }
    },
    {
      "name": "Generate Quiz",
      "request": {
        "method": "POST",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/quiz/generate?difficulty=medium&questions_per_chunk=2",
          "host": ["{{baseUrl}}"],
          "path": ["quiz", "generate"],
          "query": [
            {
              "key": "difficulty",
              "value": "medium"
            },
            {
              "key": "questions_per_chunk",
              "value": "2"
            }
          ]
        }
      }
    },
    {
      "name": "Get Quiz Questions",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/quiz/?difficulty=medium&limit=5",
          "host": ["{{baseUrl}}"],
          "path": ["quiz"],
          "query": [
            {
              "key": "difficulty",
              "value": "medium"
            },
            {
              "key": "limit",
              "value": "5"
            }
          ]
        }
      }
    },
    {
      "name": "Submit Answer",
      "request": {
        "method": "POST",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/student/submit-answer?student_id=S001&question_id=Q_001&selected_answer=Option B",
          "host": ["{{baseUrl}}"],
          "path": ["student", "submit-answer"],
          "query": [
            {
              "key": "student_id",
              "value": "S001"
            },
            {
              "key": "question_id",
              "value": "Q_001"
            },
            {
              "key": "selected_answer",
              "value": "Option B"
            }
          ]
        }
      }
    },
    {
      "name": "Get Student Profile",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/student/S001/profile",
          "host": ["{{baseUrl}}"],
          "path": ["student", "S001", "profile"]
        }
      }
    },
    {
      "name": "Get Recommended Quiz",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/student/S001/recommended-quiz",
          "host": ["{{baseUrl}}"],
          "path": ["student", "S001", "recommended-quiz"]
        }
      }
    },
    {
      "name": "Quiz Statistics",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "{{baseUrl}}/quiz/stats/summary",
          "host": ["{{baseUrl}}"],
          "path": ["quiz", "stats", "summary"]
        }
      }
    }
  ]
}
```

## Important Notes

1. **OpenAI API Key**: Make sure to add your OpenAI API key to `.env` file before testing quiz generation
2. **PDF Files**: Use the provided Peblo PDF files for testing
3. **Error Handling**: Check HTTP status codes and error messages
4. **Database**: Verify data is being stored correctly in PostgreSQL

## Common Test Cases

### PDF Upload Test
- Upload each of the 3 provided PDFs
- Verify content chunks are created
- Check metadata is stored correctly

### Quiz Generation Test
- Generate questions for each subject
- Test different difficulty levels
- Verify question quality and types

### Adaptive Difficulty Test
- Submit correct answers → difficulty should increase
- Submit incorrect answers → difficulty should decrease
- Check student profile updates

### Error Handling Test
- Upload non-PDF files → should return error
- Submit answers for non-existent questions → should return error
- Test with invalid parameters
