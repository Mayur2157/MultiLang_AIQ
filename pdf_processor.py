import logging
import PyPDF2
import io
from typing import Optional
from pathlib import Path

class DocumentProcessor:
    """Handles document text extraction with support for PDF, DOCX, TXT and multilingual content"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Try to import optional dependencies
        try:
            import docx
            self.docx_available = True
        except ImportError:
            self.docx_available = False
            self.logger.warning("python-docx not available. DOCX support disabled.")
    
    def extract_text(self, filepath: str) -> str:
        """
        Extract text from document (PDF, DOCX, or TXT)
        
        Args:
            filepath: Path to the document file
            
        Returns:
            Extracted text content
        """
        file_ext = Path(filepath).suffix.lower()
        
        if file_ext == '.pdf':
            return self._extract_from_pdf(filepath)
        elif file_ext == '.docx':
            return self._extract_from_docx(filepath)
        elif file_ext == '.txt':
            return self._extract_from_txt(filepath)
        else:
            raise Exception(f"Unsupported file format: {file_ext}")
    
    def _extract_from_pdf(self, filepath: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            filepath: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        try:
            text_content = ""
            
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Check if PDF is encrypted
                if pdf_reader.is_encrypted:
                    self.logger.warning("PDF is encrypted, attempting to decrypt")
                    try:
                        pdf_reader.decrypt('')  # Try empty password
                    except:
                        raise Exception("Cannot decrypt password-protected PDF")
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text_content += page_text + "\n"
                        else:
                            self.logger.warning(f"No text found on page {page_num + 1}")
                    except Exception as e:
                        self.logger.error(f"Error extracting text from page {page_num + 1}: {str(e)}")
                        continue
            
            if not text_content.strip():
                raise Exception("No text could be extracted from the PDF")
            
            # Clean up the text
            text_content = self._clean_text(text_content)
            
            self.logger.info(f"Successfully extracted {len(text_content)} characters from PDF")
            return text_content
            
        except Exception as e:
            self.logger.error(f"Error extracting text from PDF: {str(e)}")
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def _extract_from_docx(self, filepath: str) -> str:
        """
        Extract text from DOCX file
        
        Args:
            filepath: Path to the DOCX file
            
        Returns:
            Extracted text content
        """
        if not self.docx_available:
            raise Exception("python-docx not installed. Cannot process DOCX files.")
        
        try:
            import docx
            
            doc = docx.Document(filepath)
            text_content = ""
            
            # Extract text from paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_content += para.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_content += cell.text + " "
                    text_content += "\n"
            
            if not text_content.strip():
                raise Exception("No text could be extracted from the DOCX file")
            
            # Clean up the text
            text_content = self._clean_text(text_content)
            
            self.logger.info(f"Successfully extracted {len(text_content)} characters from DOCX")
            return text_content
            
        except Exception as e:
            self.logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise Exception(f"Failed to extract text from DOCX: {str(e)}")
    
    def _extract_from_txt(self, filepath: str) -> str:
        """
        Extract text from TXT file
        
        Args:
            filepath: Path to the TXT file
            
        Returns:
            Extracted text content
        """
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            text_content = None
            
            for encoding in encodings:
                try:
                    with open(filepath, 'r', encoding=encoding) as file:
                        text_content = file.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if text_content is None:
                raise Exception("Could not decode text file with supported encodings")
            
            if not text_content.strip():
                raise Exception("Text file is empty")
            
            # Clean up the text
            text_content = self._clean_text(text_content)
            
            self.logger.info(f"Successfully extracted {len(text_content)} characters from TXT")
            return text_content
            
        except Exception as e:
            self.logger.error(f"Error extracting text from TXT: {str(e)}")
            raise Exception(f"Failed to extract text from TXT: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing extra whitespace and formatting issues
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line:  # Skip empty lines
                cleaned_lines.append(line)
        
        # Join lines with single spaces, preserving paragraph breaks
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Remove multiple consecutive newlines
        while '\n\n\n' in cleaned_text:
            cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
        
        return cleaned_text
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> list:
        """
        Split text into overlapping chunks for better context preservation
        
        Args:
            text: Text to chunk
            chunk_size: Maximum size of each chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this is not the last chunk, try to break at a sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                search_start = max(end - 100, start)
                sentence_end = -1
                
                for i in range(end, search_start, -1):
                    if text[i] in '.।!?':  # Include Devanagari sentence ending
                        sentence_end = i + 1
                        break
                
                if sentence_end > start:
                    end = sentence_end
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks
