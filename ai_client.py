import logging
import requests
import json
import os
from typing import List, Dict, Any, Optional
from local_ai_client import LocalAIClient
from embedding_cache import EmbeddingCache

class AIClient:
    """Unified AI client using Ollama with local fallback - no external APIs required"""
    
    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        
        # Use environment variables or defaults
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        
        # Initialize local AI client for fallback
        self.local_ai = LocalAIClient()
        
        # Initialize embedding cache
        self.cache = EmbeddingCache()
        
        # Check Ollama availability
        self.ollama_available = self._check_ollama_availability()
        
        if self.ollama_available:
            self.logger.info(f"AI client initialized with Ollama model: {self.model}")
        else:
            self.logger.warning("Ollama not available. Using local AI processing only.")
    
    def _check_ollama_availability(self) -> bool:
        """Check if Ollama service is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            self.logger.debug(f"Ollama not available: {e}")
            return False
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Ollama or local fallback with caching"""
        embeddings = []
        texts_to_compute = []
        cache_indices = []
        
        # Check cache for each text
        for i, text in enumerate(texts):
            cached_embedding = self.cache.get(text)
            if cached_embedding is not None:
                embeddings.append(cached_embedding)
            else:
                embeddings.append(None)  # Placeholder
                texts_to_compute.append(text)
                cache_indices.append(i)
        
        # If all embeddings were cached, return immediately
        if not texts_to_compute:
            self.logger.info(f"Retrieved all {len(texts)} embeddings from cache")
            return embeddings
        
        # Compute missing embeddings
        if not self.ollama_available:
            computed_embeddings = self._local_embeddings(texts_to_compute)
        else:
            try:
                computed_embeddings = []
                for text in texts_to_compute:
                    # Try the correct Ollama embedding API
                    response = requests.post(
                        f"{self.base_url}/api/embeddings",
                        json={
                            "model": self.model,
                            "prompt": text
                        },
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        embedding = result.get("embedding", [])
                        if embedding and len(embedding) > 0:
                            computed_embeddings.append(embedding)
                            continue
                    
                    # Fallback to local embedding for this text
                    local_embedding = self._local_embeddings([text])[0]
                    computed_embeddings.append(local_embedding)
                
                if not computed_embeddings:
                    computed_embeddings = self._local_embeddings(texts_to_compute)
                
            except Exception as e:
                self.logger.error(f"Error generating Ollama embeddings: {str(e)}")
                computed_embeddings = self._local_embeddings(texts_to_compute)
        
        # Cache newly computed embeddings and update results
        for i, embedding in enumerate(computed_embeddings):
            original_index = cache_indices[i]
            embeddings[original_index] = embedding
            self.cache.set(texts_to_compute[i], embedding)
        
        self.logger.info(f"Generated {len(texts_to_compute)} embeddings, retrieved {len(texts) - len(texts_to_compute)} from cache")
        return embeddings
    
    def summarize_document(self, text_content: str) -> str:
        """Generate document summary using Ollama or local fallback"""
        if not self.ollama_available:
            return self._local_summary(text_content)
        
        try:
            # Create summarization prompt
            prompt = f"""Please provide a concise summary of the following document. 
            Focus on the main points and key information. Keep the summary clear and informative.
            Respond in the same language as the document.
            
            Document:
            {text_content[:3000]}
            
            Summary:"""
            
            # Try Ollama generate API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 200
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                summary = result.get("response", "").strip()
                if summary:
                    self.logger.info("Generated summary using Ollama")
                    return summary
            
            # Fallback to local summary
            return self._local_summary(text_content)
            
        except Exception as e:
            self.logger.error(f"Error generating Ollama summary: {str(e)}")
            return self._local_summary(text_content)
    
    def answer_question(self, question: str, context: str, question_language: str) -> str:
        """Answer question using Ollama or local fallback"""
        if not self.ollama_available:
            return self._local_answer(question, context, question_language)
        
        try:
            # Create language-aware prompt
            language_instruction = self._get_language_instruction(question_language)
            
            prompt = f"""{language_instruction}
            
            Based on the following context from the document, please answer the question accurately.
            If the answer is not available in the context, please say so clearly.
            
            Context:
            {context[:2000]}
            
            Question: {question}
            
            Answer:"""
            
            # Try Ollama generate API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 300
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get("response", "").strip()
                if answer:
                    self.logger.info(f"Generated answer using Ollama for question in {question_language}")
                    return answer
            
            # Fallback to local answer
            return self._local_answer(question, context, question_language)
            
        except Exception as e:
            self.logger.error(f"Error answering question with Ollama: {str(e)}")
            return self._local_answer(question, context, question_language)
    
    def detect_language_with_ai(self, text: str) -> str:
        """Detect language using Ollama or local fallback"""
        if not self.ollama_available:
            return self._local_language_detection(text)
        
        try:
            prompt = f"""Identify the primary language of the following text. 
            Respond with only the language code: 'hi' for Hindi, 'mr' for Marathi, 'te' for Telugu, 'en' for English.
            
            Text: {text[:500]}
            
            Language code:"""
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 10
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                detected = result.get("response", "").strip().lower()
                if detected in ['hi', 'mr', 'te', 'en']:
                    return detected
            
            return self._local_language_detection(text)
            
        except Exception as e:
            self.logger.error(f"Error detecting language with Ollama: {str(e)}")
            return self._local_language_detection(text)
    
    def _get_language_instruction(self, language: str) -> str:
        """Get language-specific instructions"""
        instructions = {
            'hi': 'कृपया हिंदी में उत्तर दें। Please respond in Hindi.',
            'mr': 'कृपया मराठीत उत्तर द्या। Please respond in Marathi.',
            'te': 'దయచేసి తెలుగులో సమాధానం ఇవ్వండి। Please respond in Telugu.',
            'en': 'Please respond in English.'
        }
        return instructions.get(language, 'Please respond in the same language as the question.')
    
    # Local fallback methods
    def _local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Fallback to local TF-IDF embeddings"""
        return self.local_ai.generate_local_embeddings(texts)
    
    def _local_summary(self, text_content: str) -> str:
        """Fallback to local extractive summarization"""
        return self.local_ai.generate_local_summary(text_content)
    
    def _local_answer(self, question: str, context: str, language: str) -> str:
        """Fallback to simple keyword matching"""
        try:
            # Simple keyword-based answer extraction
            question_words = set(question.lower().split())
            sentences = context.split('.')
            
            relevant_sentences = []
            for sentence in sentences:
                sentence_words = set(sentence.lower().split())
                overlap = len(question_words.intersection(sentence_words))
                if overlap > 0:
                    relevant_sentences.append((sentence.strip(), overlap))
            
            relevant_sentences.sort(key=lambda x: x[1], reverse=True)
            
            if relevant_sentences:
                answer = ". ".join([sent[0] for sent in relevant_sentences[:2]])
                return f"Based on the document: {answer}"
            else:
                return "I couldn't find relevant information in the document to answer your question."
                
        except Exception:
            return "I couldn't process your question with the available information."
    
    def _local_language_detection(self, text: str) -> str:
        """Fallback to script-based language detection"""
        try:
            # Count characters from different scripts
            devanagari_count = len([c for c in text if '\u0900' <= c <= '\u097F'])
            telugu_count = len([c for c in text if '\u0C00' <= c <= '\u0C7F'])
            english_count = len([c for c in text if 'a' <= c.lower() <= 'z'])
            
            total_chars = devanagari_count + telugu_count + english_count
            
            if total_chars == 0:
                return 'en'
            
            # Determine primary script
            if devanagari_count / total_chars > 0.3:
                # Check for Marathi vs Hindi indicators
                marathi_indicators = ['\u0923\u094d', '\u0933', '\u091d\u094d', '\u0936\u094d\u0930']
                if any(indicator in text for indicator in marathi_indicators):
                    return 'mr'
                return 'hi'
            elif telugu_count / total_chars > 0.3:
                return 'te'
            else:
                return 'en'
                
        except Exception:
            return 'en'