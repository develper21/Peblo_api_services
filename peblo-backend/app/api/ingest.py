from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
import shutil

from ..database import get_db
from ..models.source import Source
from ..models.content import ContentChunk
from ..schemas.source import SourceCreate, SourceResponse
from ..schemas.content import ContentChunkCreate, ContentChunkResponse
from ..services.pdf_processor import PDFProcessor

router = APIRouter(prefix="/ingest", tags=["ingestion"])

# PDF processor instance
pdf_processor = PDFProcessor()

@router.post("/pdf", response_model=SourceResponse)
async def ingest_pdf(
    file: UploadFile = File(...),
    grade: int = 1,
    subject: str = "General",
    topic: str = "General",
    db: Session = Depends(get_db)
):
    """Ingest a PDF file and extract content chunks"""
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Generate unique source ID
    source_id = f"SRC_{uuid.uuid4().hex[:8].upper()}"
    
    # Save uploaded file
    pdfs_dir = "pdfs"
    os.makedirs(pdfs_dir, exist_ok=True)
    file_path = os.path.join(pdfs_dir, f"{source_id}_{file.filename}")
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process PDF and extract chunks
        chunks_data = pdf_processor.process_pdf(file_path, source_id)
        
        # Create source record
        source_data = SourceCreate(
            source_id=source_id,
            filename=file.filename,
            grade=grade,
            subject=subject,
            topic=topic,
            file_path=file_path
        )
        
        db_source = Source(**source_data.dict())
        db.add(db_source)
        db.commit()
        db.refresh(db_source)
        
        # Create content chunks
        for chunk_data in chunks_data:
            db_chunk = ContentChunk(**chunk_data)
            db.add(db_chunk)
        
        db.commit()
        
        return db_source
        
    except Exception as e:
        # Cleanup on error
        if os.path.exists(file_path):
            os.remove(file_path)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@router.get("/sources", response_model=List[SourceResponse])
def get_sources(db: Session = Depends(get_db)):
    """Get all ingested sources"""
    sources = db.query(Source).all()
    return sources

@router.get("/sources/{source_id}/chunks", response_model=List[ContentChunkResponse])
def get_source_chunks(source_id: str, db: Session = Depends(get_db)):
    """Get content chunks for a specific source"""
    chunks = db.query(ContentChunk).filter(ContentChunk.source_id == source_id).all()
    return chunks

@router.get("/chunks", response_model=List[ContentChunkResponse])
def get_all_chunks(
    grade: int = None,
    subject: str = None,
    topic: str = None,
    db: Session = Depends(get_db)
):
    """Get all content chunks with optional filters"""
    query = db.query(ContentChunk).join(Source)
    
    if grade:
        query = query.filter(Source.grade == grade)
    if subject:
        query = query.filter(Source.subject.ilike(f"%{subject}%"))
    if topic:
        query = query.filter(Source.topic.ilike(f"%{topic}%"))
    
    chunks = query.all()
    return chunks
