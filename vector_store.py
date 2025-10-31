import logging
import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict, Any
import uuid
from ai_client import AIClient

class VectorStore:
    """Handles persistent vector storage using Chroma database with AI embeddings"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize AI client for embeddings
        self.ai_client = AIClient()
        
        # Initialize Chroma client with persistent storage
        self.chroma_client = chromadb.PersistentClient(
            path="./chroma_db"
        )
        
        # Create or get collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="pdf_documents",
            metadata={"description": "Multilingual PDF document chunks with AI embeddings"}
        )
        
        self.logger.info("Vector store initialized with AI processing")
    
    def _get_embeddings_for_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using AI client"""
        return self.ai_client.generate_embeddings(texts)
    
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
            try:
                from pdf_processor import DocumentProcessor
                document_processor = DocumentProcessor()
            except ImportError:
                from pdf_processor import PDFProcessor
                document_processor = PDFProcessor()
            
            # Chunk the text
            chunks = document_processor.chunk_text(text_content)
            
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
            embeddings = self._get_embeddings_for_texts(chunks)
            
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
        
        Args:
            doc_id: Document ID to search within
            query: Query text
            top_k: Number of top results to return
            
        Returns:
            List of relevant text chunks
        """
        try:
            # Generate embedding for query
            query_embedding = self._get_embeddings_for_texts([query])[0]
            
            # Search in collection with document filter using query embedding
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"doc_id": str(doc_id)}
            )
            
            if not results['documents'] or not results['documents'][0]:
                self.logger.warning(f"No similar chunks found for query in document {doc_id}")
                return []
            
            relevant_chunks = results['documents'][0]
            
            self.logger.info(f"Found {len(relevant_chunks)} relevant chunks for query")
            return relevant_chunks
            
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
