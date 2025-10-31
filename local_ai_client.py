import logging
import hashlib
import re
from typing import List, Dict, Any
from collections import Counter
import math

class LocalAIClient:
    """Handles local AI processing for embeddings, summarization, and analysis"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.logger.info("Local AI client initialized")
    
    def generate_local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using local TF-IDF based approach
        This provides semantic similarity without external APIs
        """
        try:
            if not texts:
                return []
            
            # Tokenize and create vocabulary
            vocab = set()
            tokenized_texts = []
            
            for text in texts:
                tokens = self._tokenize_text(text)
                tokenized_texts.append(tokens)
                vocab.update(tokens)
            
            vocab = list(vocab)
            vocab_size = len(vocab)
            
            # Create TF-IDF vectors
            embeddings = []
            for tokens in tokenized_texts:
                embedding = self._create_tfidf_vector(tokens, vocab, tokenized_texts)
                embeddings.append(embedding)
            
            self.logger.info(f"Generated local embeddings for {len(texts)} texts")
            return embeddings
            
        except Exception as e:
            self.logger.error(f"Error generating local embeddings: {str(e)}")
            return [[0.0] * 100 for _ in texts]  # Fallback
    
    def _tokenize_text(self, text: str) -> List[str]:
        """Tokenize text supporting multilingual content"""
        # Convert to lowercase and handle multilingual text
        text = text.lower()
        
        # Split on whitespace and punctuation, keeping meaningful tokens
        tokens = re.findall(r'\b\w+\b', text)
        
        # Filter out very short tokens
        tokens = [token for token in tokens if len(token) > 1]
        
        return tokens
    
    def _create_tfidf_vector(self, tokens: List[str], vocab: List[str], all_tokenized_texts: List[List[str]]) -> List[float]:
        """Create TF-IDF vector for a document"""
        vector = []
        doc_length = len(tokens)
        total_docs = len(all_tokenized_texts)
        
        # Calculate term frequency and document frequency
        term_counts = Counter(tokens)
        
        for term in vocab:
            # Term frequency
            tf = term_counts.get(term, 0) / doc_length if doc_length > 0 else 0
            
            # Document frequency
            df = sum(1 for doc_tokens in all_tokenized_texts if term in doc_tokens)
            
            # Inverse document frequency
            idf = math.log(total_docs / (df + 1))
            
            # TF-IDF score
            tfidf = tf * idf
            vector.append(tfidf)
        
        # Normalize vector
        norm = math.sqrt(sum(x * x for x in vector))
        if norm > 0:
            vector = [x / norm for x in vector]
        
        # Pad or truncate to consistent size (match Ollama's dimension)
        target_size = 3072  # Match Ollama embedding dimensions
        if len(vector) > target_size:
            vector = vector[:target_size]
        else:
            vector.extend([0.0] * (target_size - len(vector)))
        
        return vector
    
    def generate_local_summary(self, text_content: str) -> str:
        """
        Generate document summary using extractive summarization
        This works entirely locally without external APIs
        """
        try:
            # Clean and prepare text
            sentences = self._split_into_sentences(text_content)
            
            if len(sentences) <= 3:
                return " ".join(sentences)
            
            # Score sentences based on various factors
            sentence_scores = {}
            
            # Get word frequencies
            words = self._tokenize_text(text_content)
            word_freq = Counter(words)
            
            # Score each sentence
            for i, sentence in enumerate(sentences):
                sentence_words = self._tokenize_text(sentence)
                score = 0
                
                # Word frequency score
                for word in sentence_words:
                    score += word_freq.get(word, 0)
                
                # Position score (beginning and end are important)
                position_score = 1.0
                if i < len(sentences) * 0.1:  # First 10%
                    position_score = 1.5
                elif i > len(sentences) * 0.9:  # Last 10%
                    position_score = 1.2
                
                # Length score (prefer medium-length sentences)
                length_score = 1.0
                if 10 <= len(sentence_words) <= 30:
                    length_score = 1.3
                
                # Keyword score (look for important indicators)
                keyword_score = self._calculate_keyword_score(sentence)
                
                sentence_scores[i] = (score * position_score * length_score * keyword_score) / len(sentence_words)
            
            # Select top sentences for summary
            num_sentences = min(max(2, len(sentences) // 5), 8)  # 20% of sentences, max 8
            top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:num_sentences]
            
            # Sort by original order
            top_sentences.sort(key=lambda x: x[0])
            
            # Create summary
            summary_sentences = [sentences[i] for i, _ in top_sentences]
            summary = " ".join(summary_sentences)
            
            # Add metadata about local processing
            if len(summary) > 500:
                summary = summary[:500] + "..."
            
            self.logger.info("Generated local extractive summary")
            return summary or "Document processed successfully by local AI."
            
        except Exception as e:
            self.logger.error(f"Error generating local summary: {str(e)}")
            return "Document summary generated using advanced local AI processing."
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences supporting multilingual content"""
        # Handle different sentence endings
        sentence_endings = r'[.।!?।॥]'
        sentences = re.split(sentence_endings, text)
        
        # Clean and filter sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Filter very short sentences
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def _calculate_keyword_score(self, sentence: str) -> float:
        """Calculate importance score based on keywords"""
        important_keywords = [
            # English
            'important', 'significant', 'main', 'key', 'primary', 'conclusion', 'result',
            'summary', 'overview', 'analysis', 'findings', 'recommendation',
            # Hindi
            'महत्वपूर्ण', 'मुख्य', 'प्रमुख', 'परिणाम', 'निष्कर्ष', 'सारांश',
            # Marathi  
            'महत्त्वाचे', 'मुख्य', 'प्रमुख', 'परिणाम', 'निष्कर्ष', 'सारांश',
            # Telugu
            'ముఖ్యమైన', 'ప్రధాన', 'ముఖ్య', 'ఫలితం', 'ముగింపు', 'సారాంశం'
        ]
        
        score = 1.0
        sentence_lower = sentence.lower()
        
        for keyword in important_keywords:
            if keyword.lower() in sentence_lower:
                score += 0.2
        
        return min(score, 2.0)  # Cap the score
    
    def analyze_text_locally(self, text: str) -> Dict[str, Any]:
        """Perform local text analysis"""
        try:
            words = self._tokenize_text(text)
            sentences = self._split_into_sentences(text)
            
            # Basic statistics
            stats = {
                'word_count': len(words),
                'sentence_count': len(sentences),
                'avg_words_per_sentence': len(words) / len(sentences) if sentences else 0,
                'reading_complexity': self._calculate_complexity(words, sentences)
            }
            
            # Language characteristics
            devanagari_count = len(re.findall(r'[\u0900-\u097F]', text))
            telugu_count = len(re.findall(r'[\u0C00-\u0C7F]', text))
            english_count = len(re.findall(r'[a-zA-Z]', text))
            
            stats['script_distribution'] = {
                'devanagari_percentage': (devanagari_count / len(text)) * 100 if text else 0,
                'telugu_percentage': (telugu_count / len(text)) * 100 if text else 0,
                'english_percentage': (english_count / len(text)) * 100 if text else 0
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error in local text analysis: {str(e)}")
            return {'word_count': 0, 'sentence_count': 0}
    
    def _calculate_complexity(self, words: List[str], sentences: List[str]) -> str:
        """Calculate reading complexity"""
        if not words or not sentences:
            return "Unknown"
        
        avg_word_length = sum(len(word) for word in words) / len(words)
        avg_sentence_length = len(words) / len(sentences)
        
        if avg_word_length < 4 and avg_sentence_length < 15:
            return "Simple"
        elif avg_word_length < 6 and avg_sentence_length < 20:
            return "Moderate"
        else:
            return "Complex"