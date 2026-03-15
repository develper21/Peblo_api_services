import fitz  # PyMuPDF
import re
from typing import List, Dict, Any
import uuid

class PDFProcessor:
    def __init__(self):
        self.chunk_size = 500  # words per chunk
        self.overlap = 50     # words overlap between chunks
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            document = fitz.open(pdf_path)
            text = ""
            for page_num in range(len(document)):
                page = document.load_page(page_num)
                text += page.get_text()
            document.close()
            return self.clean_text(text)
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove page numbers and headers/footers
        text = re.sub(r'Page \d+ of \d+', '', text)
        text = re.sub(r'\d+\s*$', '', text, flags=re.MULTILINE)
        # Clean up special characters
        text = re.sub(r'[^\w\s\.\,\?\!\;\:\-\(\)]', ' ', text)
        return text.strip()
    
    def chunk_text(self, text: str, source_id: str) -> List[Dict[str, Any]]:
        """Split text into manageable chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk = {
                "chunk_id": f"{source_id}_CH_{str(len(chunks) + 1).zfill(3)}",
                "source_id": source_id,
                "chunk_text": chunk_text,
                "chunk_order": len(chunks) + 1,
                "word_count": len(chunk_words)
            }
            chunks.append(chunk)
        
        return chunks
    
    def process_pdf(self, pdf_path: str, source_id: str) -> List[Dict[str, Any]]:
        """Main method to process PDF and return chunks"""
        text = self.extract_text_from_pdf(pdf_path)
        return self.chunk_text(text, source_id)
