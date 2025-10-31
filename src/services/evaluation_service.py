"""Evaluation Service for BharatQA - Handles answer quality metrics."""
import logging
import re
from typing import Dict, Any
from difflib import SequenceMatcher

class EvaluationService:
    """Service for evaluating answer quality and generating metrics."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def evaluate_answer(self, question: str, answer: str, context: str) -> Dict[str, Any]:
        """
        Evaluate answer quality using multiple metrics.
        
        Args:
            question: The question asked
            answer: The generated answer
            context: The context used to generate the answer
            
        Returns:
            Dictionary of evaluation metrics
        """
        try:
            metrics = {
                'semantic_similarity': self._calculate_semantic_similarity(answer, context),
                'length_score': self._calculate_length_score(answer),
                'keyword_coverage': self._calculate_keyword_coverage(question, answer),
                'coherence_score': self._calculate_coherence_score(answer),
                'overall_score': 0.0
            }
            
            # Calculate overall score as weighted average
            weights = {
                'semantic_similarity': 0.3,
                'length_score': 0.2,
                'keyword_coverage': 0.3,
                'coherence_score': 0.2
            }
            
            overall_score = sum(metrics[key] * weights[key] for key in weights)
            metrics['overall_score'] = round(overall_score, 3)
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error evaluating answer: {str(e)}")
            # Return default metrics if evaluation fails
            return {
                'semantic_similarity': 0.5,
                'length_score': 0.5,
                'keyword_coverage': 0.5,
                'coherence_score': 0.5,
                'overall_score': 0.5
            }
    
    def _calculate_semantic_similarity(self, answer: str, context: str) -> float:
        """Calculate semantic similarity between answer and context."""
        if not answer or not context:
            return 0.0
        
        # Use sequence matcher for basic similarity
        similarity = SequenceMatcher(None, answer.lower(), context.lower()).ratio()
        return round(similarity, 3)
    
    def _calculate_length_score(self, answer: str) -> float:
        """Calculate score based on answer length (optimal length between 50-300 words)."""
        if not answer:
            return 0.0
        
        word_count = len(answer.split())
        
        # Score based on optimal length range
        if 50 <= word_count <= 300:
            return 1.0
        elif 20 <= word_count < 50:
            return 0.7
        elif 300 < word_count <= 500:
            return 0.7
        elif 10 <= word_count < 20:
            return 0.4
        elif 500 < word_count <= 1000:
            return 0.4
        else:
            return 0.1
    
    def _calculate_keyword_coverage(self, question: str, answer: str) -> float:
        """Calculate how well answer covers keywords from question."""
        if not question or not answer:
            return 0.0
        
        # Extract keywords from question (simple approach)
        question_words = set(re.findall(r'\b\w+\b', question.lower()))
        answer_words = set(re.findall(r'\b\w+\b', answer.lower()))
        
        if not question_words:
            return 0.0
        
        # Calculate coverage
        coverage = len(question_words.intersection(answer_words)) / len(question_words)
        return round(coverage, 3)
    
    def _calculate_coherence_score(self, answer: str) -> float:
        """Calculate answer coherence based on structure and completeness."""
        if not answer:
            return 0.0
        
        # Basic coherence checks
        score = 1.0
        
        # Check for completeness indicators
        if len(answer) < 10:
            score -= 0.3
        
        # Check for sentence structure
        sentences = re.split(r'[.!?]+', answer)
        if len(sentences) < 2 and len(answer) > 50:
            score -= 0.2
        
        # Check for common response patterns
        negative_patterns = [
            r'\b(i don\'t know|i cannot|not available|not found|couldn\'t find)\b'
        ]
        for pattern in negative_patterns:
            if re.search(pattern, answer.lower()):
                score -= 0.3
        
        return max(0.0, min(1.0, round(score, 3)))