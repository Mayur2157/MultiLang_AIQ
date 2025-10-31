"""AI Service for BharatQA - Unified AI client using Ollama with local fallback."""
import logging
import os
from typing import List
from src.services.cache_service import CacheService

class AIService:
    """Unified AI service using Ollama with local fallback - no external APIs required"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Configuration - try to get from Flask config, fallback to environment
        try:
            from flask import current_app
            self.base_url = current_app.config.get('OLLAMA_BASE_URL', os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434'))
            self.model = current_app.config.get('OLLAMA_MODEL', os.environ.get('OLLAMA_MODEL', 'llama3.2:3b'))
            cache_dir = current_app.config.get('CACHE_DIR', None)
        except (RuntimeError, ImportError):
            # Not in Flask context, use environment variables
            self.base_url = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
            self.model = os.environ.get('OLLAMA_MODEL', 'llama3.2:3b')
            cache_dir = None
        
        # Initialize cache service with config path if available
        self.cache_service = CacheService(cache_dir=cache_dir)
        
        # Check Ollama availability
        self.ollama_available = self._check_ollama_availability()
        
        if self.ollama_available:
            self.logger.info(f"AI service initialized with Ollama model: {self.model}")
        else:
            self.logger.warning("Ollama not available. Using local AI processing only.")
    
    def _check_ollama_availability(self) -> bool:
        """Check if Ollama service is running"""
        try:
            import requests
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
            cached_embedding = self.cache_service.get(text)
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
                    import requests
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
            self.cache_service.set(texts_to_compute[i], embedding)
        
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
            import requests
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
            
            # Enhanced prompt for cross-lingual understanding
            context_note = ""
            if not context or len(context.strip()) < 50:
                context_note = "\nNOTE: Limited context available. Use your knowledge to provide the best answer based on what is available."
            elif len(context.strip()) > 0:
                context_note = f"\nContext is available ({len(context)} characters). Please carefully read and extract relevant information."
            
            # Detect context language for better instructions
            try:
                from src.services.language_service import LanguageService
                temp_ls = LanguageService()
                context_language = temp_ls.detect_language(context[:500]) if context else 'en'
                cross_lingual_note = ""
                if context_language != question_language and context:
                    cross_lingual_note = f"\nIMPORTANT: The context is in {context_language.upper()} but the question is in {question_language.upper()}. You can understand content in any language. Read the context, understand it, and provide your answer in {question_language.upper()}."
            except:
                cross_lingual_note = ""
            
            prompt = f"""{language_instruction}

CRITICAL INSTRUCTIONS FOR ANSWERING:
1. Question Language: {question_language.upper()}
2. Answer Language: You MUST answer ONLY in {question_language.upper()} language.
3. Cross-Language Understanding: The context below may be in English or another language - this is NORMAL and EXPECTED. You can understand content in any language.
4. Your Task: Read and understand the context (regardless of its language), extract the relevant information, and provide the answer in {question_language.upper()}.
5. Example: If question asks "कौन आयोजित कर रहा है?" and context says "organized by IndiaAI", answer "IndiaAI इस प्रतियोगिता को आयोजित कर रहा है" or similar in {question_language.upper()}.
{cross_lingual_note}

{context_note}

CONTEXT FROM DOCUMENT:
{context[:3000] if context else "No context available in the document."}

QUESTION (in {question_language.upper()}): 
{question}

Remember: Answer in {question_language.upper()} language, even if context is in English. Extract information and provide the answer in the question's language.

ANSWER (in {question_language.upper()} only):"""
            
            # Try Ollama generate API
            import requests
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,  # Slightly higher for better multilingual responses
                        "num_predict": 500,  # More tokens for multilingual answers
                        "top_p": 0.9
                    }
                },
                timeout=90  # Longer timeout for multilingual processing
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get("response", "").strip()
                if answer:
                    # Clean up answer - remove any "Answer:" prefix if model added it
                    if answer.lower().startswith("answer:"):
                        answer = answer[7:].strip()
                    if answer.startswith("ANSWER:"):
                        answer = answer[7:].strip()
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
            
            import requests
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
            'hi': 'आपको प्रश्न का उत्तर हिंदी में देना है। कृपया केवल हिंदी में उत्तर दें।\nPlease answer the question in Hindi only. Respond strictly in Hindi.',
            'mr': 'आपणाला प्रश्नाचे उत्तर मराठीत देणे आवश्यक आहे। कृपया केवळ मराठीत उत्तर द्या।\nPlease answer the question in Marathi only. Respond strictly in Marathi.',
            'te': 'దయచేసి ప్రశ్నకు తెలుగులో మాత్రమే సమాధానం ఇవ్వండి।\nPlease answer the question in Telugu only. Respond strictly in Telugu.',
            'en': 'Please answer the question in English only. Respond strictly in English.'
        }
        return instructions.get(language, 'Please answer the question in the same language as the question was asked.')
    
    # Local fallback methods (these would import from local_ai_client)
    def _local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Fallback to local TF-IDF embeddings"""
        # This would import and use the local AI client
        from local_ai_client import LocalAIClient
        local_ai = LocalAIClient()
        return local_ai.generate_local_embeddings(texts)
    
    def _local_summary(self, text_content: str) -> str:
        """Fallback to local extractive summarization"""
        from local_ai_client import LocalAIClient
        local_ai = LocalAIClient()
        return local_ai.generate_local_summary(text_content)
    
    def _local_answer(self, question: str, context: str, language: str) -> str:
        """Fallback to simple keyword matching with language-aware responses"""
        try:
            if not context or len(context.strip()) < 20:
                # Return in appropriate language
                responses = {
                    'hi': "दस्तावेज़ में इस प्रश्न का उत्तर नहीं मिला।",
                    'mr': 'दस्तावेजात या प्रश्नाचे उत्तर सापडले नाही.',
                    'te': 'ప్రశ్నకు సమాధానం పత్రంలో కనిపించలేదు.',
                    'en': "I couldn't find relevant information in the document to answer your question."
                }
                return responses.get(language, responses['en'])
            
            # Simple keyword-based answer extraction
            question_words = set(question.lower().split())
            sentences = context.split('.')
            
            relevant_sentences = []
            for sentence in sentences:
                if len(sentence.strip()) < 10:
                    continue
                sentence_words = set(sentence.lower().split())
                overlap = len(question_words.intersection(sentence_words))
                if overlap > 0:
                    relevant_sentences.append((sentence.strip(), overlap))
            
            relevant_sentences.sort(key=lambda x: x[1], reverse=True)
            
            if relevant_sentences:
                answer = ". ".join([sent[0] for sent in relevant_sentences[:2]])
                # Return with language-appropriate prefix
                prefixes = {
                    'hi': "दस्तावेज़ के अनुसार: ",
                    'mr': 'दस्तावेजानुसार: ',
                    'te': 'పత్రం ప్రకారం: ',
                    'en': "Based on the document: "
                }
                return prefixes.get(language, "Based on the document: ") + answer
            else:
                responses = {
                    'hi': "दस्तावेज़ में इस प्रश्न का उत्तर नहीं मिला।",
                    'mr': 'दस्तावेजात या प्रश्नाचे उत्तर सापडले नाही.',
                    'te': 'ప్రశ్నకు సమాధానం పత్రంలో కనిపించలేదు.',
                    'en': "I couldn't find relevant information in the document to answer your question."
                }
                return responses.get(language, responses['en'])
                
        except Exception:
            responses = {
                'hi': "प्रश्न को संसाधित करने में त्रुटि हुई।",
                'mr': 'प्रश्न प्रक्रिया करताना त्रुटी आली.',
                'te': 'ప్రశ్నను ప్రాసెస్ చేయడంలో లోపం.',
                'en': "I couldn't process your question with the available information."
            }
            return responses.get(language, responses['en'])
    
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
                # Check for Marathi vs Hindi using common words and patterns
                marathi_score = 0
                hindi_score = 0
                
                # Common Marathi words and patterns
                marathi_indicators = [
                    'चे', 'चा', 'ची', 'च्या',  # Marathi genitive markers
                    'काय',  # Marathi "what"
                    'कसे',  # Marathi "how"
                    'कोणते', 'कोणती', 'कोणता',  # Marathi "which"
                    'आहे', 'आहेत',  # Marathi "is/are"
                    'म्हणून', 'पण', 'म्हणजे',  # Marathi common words
                    '\u0923\u094d', '\u0933',  # Specific Marathi characters
                ]
                
                # Common Hindi words and patterns
                hindi_indicators = [
                    'क्या',  # Hindi "what"
                    'कैसे',  # Hindi "how"
                    'कौन',  # Hindi "who"
                    'का', 'के', 'की',  # Hindi genitive markers
                    'है', 'हैं',  # Hindi "is/are"
                    'लेकिन',  # Hindi "but"
                ]
                
                text_lower = text.lower()
                
                # Count Marathi indicators
                for indicator in marathi_indicators:
                    if indicator in text or indicator.lower() in text_lower:
                        marathi_score += 1
                
                # Count Hindi indicators
                for indicator in hindi_indicators:
                    if indicator in text or indicator.lower() in text_lower:
                        hindi_score += 1
                
                # Check for specific Marathi character patterns
                if '\u0923\u094d' in text or '\u0933' in text:
                    marathi_score += 2
                
                # Check for Marathi-specific transliteration patterns
                if 'चॅ' in text or 'ऑ' in text:
                    marathi_score += 1
                
                # Determine language based on scores
                if marathi_score > hindi_score:
                    return 'mr'
                elif hindi_score > marathi_score:
                    return 'hi'
                else:
                    # Check distinctive words
                    distinctive_marathi = ['चे', 'चा', 'ची', 'च्या', 'काय']
                    distinctive_hindi = ['क्या', 'का', 'के', 'की']
                    
                    marathi_distinct = sum(1 for word in distinctive_marathi if word in text)
                    hindi_distinct = sum(1 for word in distinctive_hindi if word in text)
                    
                    if marathi_distinct > hindi_distinct:
                        return 'mr'
                    elif hindi_distinct > marathi_distinct:
                        return 'hi'
                    else:
                        return 'hi'  # Default to Hindi if unclear
            elif telugu_count / total_chars > 0.3:
                return 'te'
            else:
                return 'en'
                
        except Exception:
            return 'en'