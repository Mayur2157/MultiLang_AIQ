"""Helper functions for BharatQA application."""
import re
from typing import List, Dict, Any

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove potentially dangerous characters."""
    # Remove path traversal attempts and other dangerous characters
    sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', filename)
    # Limit length
    if len(sanitized) > 255:
        sanitized = sanitized[:255]
    return sanitized

def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size_float = float(size_bytes)
    while size_float >= 1024 and i < len(size_names) - 1:
        size_float /= 1024.0
        i += 1
    
    return f"{size_float:.1f} {size_names[i]}"

def validate_language_code(lang_code: str) -> bool:
    """Validate if language code is supported."""
    supported_languages = ['en', 'hi', 'mr', 'te']
    return lang_code in supported_languages

def chunk_text_by_sentences(text: str, max_chunk_size: int = 1000) -> List[str]:
    """Split text into chunks by sentences, respecting max chunk size."""
    # Split by sentence endings
    sentences = re.split(r'[.!?]+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        # Check if adding this sentence would exceed chunk size
        if len(current_chunk) + len(sentence) + 1 <= max_chunk_size:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
        else:
            # Save current chunk and start new one
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = sentence
    
    # Add final chunk
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

def calculate_text_statistics(text: str) -> Dict[str, Any]:
    """Calculate basic statistics for text."""
    if not text:
        return {
            'character_count': 0,
            'word_count': 0,
            'sentence_count': 0,
            'paragraph_count': 0
        }
    
    # Character count
    char_count = len(text)
    
    # Word count
    words = re.findall(r'\b\w+\b', text)
    word_count = len(words)
    
    # Sentence count
    sentences = re.split(r'[.!?]+', text)
    sentence_count = len([s for s in sentences if s.strip()])
    
    # Paragraph count
    paragraphs = text.split('\n\n')
    paragraph_count = len([p for p in paragraphs if p.strip()])
    
    return {
        'character_count': char_count,
        'word_count': word_count,
        'sentence_count': sentence_count,
        'paragraph_count': paragraph_count
    }