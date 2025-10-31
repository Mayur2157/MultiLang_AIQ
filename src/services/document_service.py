"""Document Service for BharatQA - Handles document processing and storage."""
import logging
import os
from src.models import db
from src.models.document import Document
from src.models.qa_interaction import QAInteraction
from src.services.ai_service import AIService
from src.services.vector_service import VectorService
from src.services.language_service import LanguageService

class DocumentService:
    """Service for document processing and management."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.ai_service = AIService()
        self.vector_service = VectorService()
        self.language_service = LanguageService()
    
    def process_document(self, filepath: str, original_filename: str, unique_filename: str):
        """Process a document file and store it in the system."""
        try:
            # Import DocumentProcessor (or PDFProcessor for backward compatibility)
            try:
                from pdf_processor import DocumentProcessor
            except ImportError:
                from pdf_processor import DocumentProcessor
            
            document_processor = DocumentProcessor()
            
            # Extract text from document (PDF, DOCX, TXT)
            text_content = document_processor.extract_text(filepath)
            
            if not text_content.strip():
                return {'error': 'Could not extract text from document'}
            
            # Detect language
            detected_language = self.language_service.detect_language(text_content)
            
            # Generate summary
            summary = self.ai_service.summarize_document(text_content)
            
            # Create document record
            document = Document(
                filename=original_filename,
                filepath=unique_filename,
                language=detected_language,
                summary=summary
            )
            db.session.add(document)
            db.session.commit()
            
            # Process and store in vector database
            self.vector_service.process_and_store_document(
                document.id, 
                text_content, 
                detected_language
            )
            
            return {
                'document_id': document.id,
                'filename': original_filename,
                'language': detected_language,
                'summary': summary,
                'message': 'Document processed successfully'
            }
            
        except Exception as e:
            self.logger.error(f"Error processing document: {str(e)}")
            return {'error': f'Error processing document: {str(e)}'}
    
    def get_document(self, doc_id: int):
        """Get document by ID."""
        try:
            document = Document.query.get(doc_id)
            if document:
                return document.to_dict()
            return None
        except Exception as e:
            self.logger.error(f"Error getting document {doc_id}: {str(e)}")
            return None
    
    def list_documents(self):
        """Get list of all documents."""
        try:
            documents = Document.query.all()
            return [doc.to_dict() for doc in documents]
        except Exception as e:
            self.logger.error(f"Error listing documents: {str(e)}")
            return []
    
    def delete_document(self, doc_id: int):
        """Delete a document and all associated data."""
        try:
            document = Document.query.get(doc_id)
            if not document:
                return {'error': 'Document not found'}
            
            # Remove file
            try:
                from flask import current_app
                upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
            except (RuntimeError, ImportError):
                upload_folder = 'uploads'
            filepath = os.path.join(upload_folder, document.filepath)
            if os.path.exists(filepath):
                os.remove(filepath)
            
            # Remove from vector store
            self.vector_service.delete_document(doc_id)
            
            # Remove from database
            db.session.delete(document)
            db.session.commit()
            
            return {'message': 'Document deleted successfully'}
            
        except Exception as e:
            self.logger.error(f"Error deleting document {doc_id}: {str(e)}")
            return {'error': f'Error deleting document: {str(e)}'}