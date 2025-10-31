"""Vector Service for BharatQA - Handles vector storage and similarity search."""
import logging
import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict, Any
from src.services.ai_service import AIService

class VectorService:
    """Handles persistent vector storage using Chroma database"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize AI service for embeddings
        self.ai_service = AIService()
        
        # Get Chroma DB path from config if available
        try:
            from flask import current_app
            chroma_db_path = current_app.config.get('CHROMA_DB_DIR', './chroma_db')
        except (RuntimeError, ImportError):
            # Not in Flask context, use default
            chroma_db_path = './chroma_db'
        
        # Initialize Chroma client with persistent storage
        self.chroma_client = chromadb.PersistentClient(
            path=chroma_db_path
        )
        
        # Create or get collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="pdf_documents",
            metadata={"description": "Multilingual PDF document chunks with AI embeddings"}
        )
        
        self.logger.info("Vector service initialized with AI processing")
    
    def process_and_store_document(self, doc_id: int, text_content: str, language: str):
        """
        Process document text and store in vector database
        
        Args:
            doc_id: Document ID from database
            text_content: Full text content of the document
            language: Detected language of the document
        """
        try:
            # Import here to avoid circular imports
            from pdf_processor import DocumentProcessor
            pdf_processor = DocumentProcessor()
            
            # Chunk the text
            chunks = pdf_processor.chunk_text(text_content)
            
            if not chunks:
                raise Exception("No text chunks created from document")
            
            # Prepare data for storage
            chunk_ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    "doc_id": str(doc_id),
                    "chunk_index": i,
                    "language": str(language),
                    "chunk_length": len(chunk)
                }
                for i, chunk in enumerate(chunks)
            ]
            
            # Generate embeddings for chunks
            embeddings = self.ai_service.generate_embeddings(chunks)
            
            # Store in Chroma with custom embeddings
            self.collection.add(
                documents=chunks,
                metadatas=metadatas,  # type: ignore
                ids=chunk_ids,
                embeddings=embeddings  # type: ignore
            )
            
            self.logger.info(f"Stored {len(chunks)} chunks for document {doc_id}")
            
        except Exception as e:
            self.logger.error(f"Error storing document {doc_id}: {str(e)}")
            raise Exception(f"Failed to store document in vector database: {str(e)}")
    
    def search_similar_chunks(self, doc_id: int, query: str, top_k: int = 3) -> List[str]:
        """
        Search for similar chunks within a specific document using custom embeddings
        Uses multiple strategies for better cross-lingual retrieval
        
        Args:
            doc_id: Document ID to search within
            query: Query text
            top_k: Number of top results to return
            
        Returns:
            List of relevant text chunks
        """
        try:
            # Strategy 1: Semantic search with embeddings (primary method)
            query_embedding = self.ai_service.generate_embeddings([query])[0]
            
            # Try with larger top_k first for better cross-lingual matching
            search_k = max(top_k * 3, 10)  # Search more, return top results
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=search_k,
                where={"doc_id": str(doc_id)}
            )
            
            if results['documents'] and results['documents'][0]:
                relevant_chunks = results['documents'][0][:top_k]
                # If we got results, return them
                if relevant_chunks:
                    self.logger.info(f"Found {len(relevant_chunks)} relevant chunks using semantic search")
                    return relevant_chunks
            
            # Strategy 2: If semantic search failed or returned poor results, try keyword search
            self.logger.info("Semantic search returned limited results, trying keyword fallback")
            
            # Get all chunks for this document and do keyword matching
            try:
                all_results = self.collection.get(where={"doc_id": str(doc_id)})
            except Exception as e:
                self.logger.error(f"Error getting all chunks: {e}")
                all_results = {'documents': []}
            
            if all_results.get('documents'):
                # Extract keywords from query (simple word extraction, handle multilingual)
                query_words = set(query.lower().split())
                
                # Cross-lingual keyword mapping for common concepts
                # This helps match Hindi/Marathi questions to English documents
                cross_lingual_keywords = {
                    # Hindi/Marathi -> English common terms
                    'आयोजित': ['organize', 'organizing', 'organizer', 'organized'],
                    'आयोजन': ['organization', 'event', 'challenge', 'competition'],
                    'कौन': ['who', 'which'],
                    'क्या': ['what'],
                    'कैसे': ['how'],
                    'कब': ['when'],
                    'कहाँ': ['where'],
                    'क्यों': ['why'],
                    'उद्देश्य': ['objective', 'purpose', 'goal', 'aim'],
                    'मुख्य': ['main', 'primary', 'key', 'major'],
                    'प्रतियोगिता': ['competition', 'challenge', 'contest'],
                    'चुनौती': ['challenge'],
                }
                
                # Add English equivalents to query words for better matching
                for word in list(query_words):
                    # Check for Devanagari script words (Hindi/Marathi)
                    if any('\u0900' <= c <= '\u097F' for c in word):
                        # Add English equivalents
                        for key, equivalents in cross_lingual_keywords.items():
                            if key in word or word in key:
                                query_words.update(equivalents)
                
                # Also extract common English keywords that might appear in transliterated queries
                # For questions like "कौन आयोजित कर रहा है" looking for "organize", "challenge", etc.
                
                # Score chunks based on keyword overlap
                scored_chunks = []
                for chunk in all_results['documents']:
                    if not chunk:
                        continue
                    chunk_words = set(chunk.lower().split())
                    overlap = len(query_words.intersection(chunk_words))
                    
                    # Also check for partial substring matches (handles transliteration)
                    partial_score = 0
                    for qw in query_words:
                        if len(qw) > 3:  # Only for meaningful words
                            for cw in chunk_words:
                                if len(cw) > 3:
                                    # Check if one contains the other (transliteration match)
                                    if qw in cw or cw in qw:
                                        partial_score += 0.3
                    
                    total_score = overlap + partial_score
                    if total_score > 0:
                        scored_chunks.append((total_score, chunk))
                
                # Sort by score and return top_k
                scored_chunks.sort(key=lambda x: x[0], reverse=True)
                keyword_results = [chunk for score, chunk in scored_chunks[:top_k]]
                
                if keyword_results:
                    self.logger.info(f"Found {len(keyword_results)} relevant chunks using keyword search")
                    return keyword_results
            
            # Strategy 3: If still no results, return first few chunks (fallback)
            if all_results.get('documents'):
                fallback_chunks = [chunk for chunk in all_results['documents'][:top_k] if chunk]
                if fallback_chunks:
                    self.logger.warning(f"Using fallback: returning first {len(fallback_chunks)} chunks")
                    return fallback_chunks
            
            self.logger.warning(f"No chunks found for document {doc_id}")
            return []
            
        except Exception as e:
            self.logger.error(f"Error searching for similar chunks: {str(e)}")
            return []
    
    def delete_document(self, doc_id: int):
        """
        Delete all chunks belonging to a specific document
        
        Args:
            doc_id: Document ID to delete
        """
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"doc_id": str(doc_id)}
            )
            
            if results['ids']:
                # Delete all chunks for this document
                self.collection.delete(ids=results['ids'])
                self.logger.info(f"Deleted {len(results['ids'])} chunks for document {doc_id}")
            else:
                self.logger.warning(f"No chunks found for document {doc_id}")
                
        except Exception as e:
            self.logger.error(f"Error deleting document {doc_id} from vector store: {str(e)}")
            raise Exception(f"Failed to delete document from vector database: {str(e)}")
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector collection"""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection.name
            }
        except Exception as e:
            self.logger.error(f"Error getting collection stats: {str(e)}")
            return {"total_chunks": 0, "collection_name": "unknown"}