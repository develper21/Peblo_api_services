from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .api import ingest, quiz, student

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Peblo AI Backend",
    description="Mini Content Ingestion + Adaptive Quiz Engine",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingest.router)
app.include_router(quiz.router)
app.include_router(student.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Peblo AI Backend API",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
