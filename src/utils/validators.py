"""Validation utilities for BharatQA application."""
from typing import List, Dict, Any
import re

def validate_file_upload(filename: str, file_content: bytes, max_size: int = 16 * 1024 * 1024) -> Dict[str, Any]:
    """Validate file upload parameters."""
    errors = []
    
    # Check filename
    if not filename or not isinstance(filename, str):
        errors.append("Filename is required")
    elif len(filename) > 255:
        errors.append("Filename too long (max 255 characters)")
    elif re.search(r'[<>:"/\\|?*\x00-\x1f]', filename):
        errors.append("Filename contains invalid characters")
    
    # Check file size
    if len(file_content) > max_size:
        errors.append(f"File too large (max {max_size // (1024*1024)}MB)")
    
    # Check file extension
    allowed_extensions = {'pdf', 'docx', 'txt'}
    if '.' not in filename:
        errors.append("File must have an extension")
    else:
        ext = filename.rsplit('.', 1)[1].lower()
        if ext not in allowed_extensions:
            errors.append(f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }

def validate_question(question: str) -> Dict[str, Any]:
    """Validate question text."""
    errors = []
    
    if not question or not isinstance(question, str):
        errors.append("Question is required")
    elif len(question.strip()) < 1:
        errors.append("Question cannot be empty")
    elif len(question) > 2000:
        errors.append("Question too long (max 2000 characters)")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }

def validate_document_id(doc_id: Any) -> Dict[str, Any]:
    """Validate document ID."""
    errors = []
    
    if doc_id is None:
        errors.append("Document ID is required")
    elif not isinstance(doc_id, int) and not (isinstance(doc_id, str) and doc_id.isdigit()):
        errors.append("Document ID must be a number")
    elif int(doc_id) <= 0:
        errors.append("Document ID must be positive")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }

def validate_rating(rating: Any) -> Dict[str, Any]:
    """Validate user rating (1-5 scale)."""
    errors = []
    
    if rating is None:
        errors.append("Rating is required")
    elif not isinstance(rating, int) and not (isinstance(rating, str) and rating.isdigit()):
        errors.append("Rating must be a number")
    else:
        rating_int = int(rating)
        if rating_int < 1 or rating_int > 5:
            errors.append("Rating must be between 1 and 5")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }

def validate_feedback(feedback: str) -> Dict[str, Any]:
    """Validate user feedback text."""
    errors = []
    
    if feedback and not isinstance(feedback, str):
        errors.append("Feedback must be text")
    elif feedback and len(feedback) > 1000:
        errors.append("Feedback too long (max 1000 characters)")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }