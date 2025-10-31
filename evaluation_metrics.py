import logging
import re
from typing import List, Dict, Tuple
from collections import Counter
import math

class EvaluationMetrics:
    """Evaluate answer quality using various metrics"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_bleu(self, reference: str, candidate: str, max_n: int = 4) -> float:
        """
        Calculate BLEU score (simplified version)
        
        Args:
            reference: Reference/ground truth text
            candidate: Generated answer
            max_n: Maximum n-gram size (default 4)
            
        Returns:
            BLEU score between 0 and 1
        """
        try:
            ref_tokens = self._tokenize(reference)
            cand_tokens = self._tokenize(candidate)
            
            if not cand_tokens or not ref_tokens:
                return 0.0
            
            # Calculate precision for each n-gram size
            precisions = []
            for n in range(1, max_n + 1):
                ref_ngrams = self._get_ngrams(ref_tokens, n)
                cand_ngrams = self._get_ngrams(cand_tokens, n)
                
                if not cand_ngrams:
                    precisions.append(0.0)
                    continue
                
                matches = sum((Counter(cand_ngrams) & Counter(ref_ngrams)).values())
                precision = matches / len(cand_ngrams) if cand_ngrams else 0
                precisions.append(precision)
            
            # Calculate geometric mean
            if all(p > 0 for p in precisions):
                bleu = math.exp(sum(math.log(p) for p in precisions) / len(precisions))
            else:
                bleu = 0.0
            
            # Apply brevity penalty
            bp = min(1.0, math.exp(1 - len(ref_tokens) / len(cand_tokens)))
            
            return bleu * bp
            
        except Exception as e:
            self.logger.error(f"Error calculating BLEU: {str(e)}")
            return 0.0
    
    def calculate_rouge_l(self, reference: str, candidate: str) -> float:
        """
        Calculate ROUGE-L score (Longest Common Subsequence)
        
        Args:
            reference: Reference/ground truth text
            candidate: Generated answer
            
        Returns:
            ROUGE-L F1 score between 0 and 1
        """
        try:
            ref_tokens = self._tokenize(reference)
            cand_tokens = self._tokenize(candidate)
            
            if not ref_tokens or not cand_tokens:
                return 0.0
            
            lcs_length = self._lcs_length(ref_tokens, cand_tokens)
            
            recall = lcs_length / len(ref_tokens) if ref_tokens else 0
            precision = lcs_length / len(cand_tokens) if cand_tokens else 0
            
            if precision + recall == 0:
                return 0.0
            
            f1 = (2 * precision * recall) / (precision + recall)
            return f1
            
        except Exception as e:
            self.logger.error(f"Error calculating ROUGE-L: {str(e)}")
            return 0.0
    
    def calculate_semantic_similarity(self, question: str, answer: str, context: str) -> float:
        """
        Calculate semantic relevance score based on keyword overlap
        
        Args:
            question: User question
            answer: Generated answer
            context: Source context
            
        Returns:
            Relevance score between 0 and 1
        """
        try:
            question_tokens = set(self._tokenize(question.lower()))
            answer_tokens = set(self._tokenize(answer.lower()))
            context_tokens = set(self._tokenize(context.lower()))
            
            # Remove common stop words (simplified)
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                         'is', 'was', 'are', 'were', 'be', 'been', 'have', 'has', 'had'}
            
            question_tokens -= stop_words
            answer_tokens -= stop_words
            context_tokens -= stop_words
            
            if not question_tokens or not answer_tokens:
                return 0.0
            
            # Calculate overlap between question and answer
            q_a_overlap = len(question_tokens & answer_tokens) / len(question_tokens)
            
            # Calculate overlap between answer and context
            a_c_overlap = len(answer_tokens & context_tokens) / len(answer_tokens) if answer_tokens else 0
            
            # Combined score (weighted average)
            relevance = (0.4 * q_a_overlap) + (0.6 * a_c_overlap)
            
            return relevance
            
        except Exception as e:
            self.logger.error(f"Error calculating semantic similarity: {str(e)}")
            return 0.0
    
    def calculate_answer_length_score(self, answer: str, min_words: int = 5, max_words: int = 200) -> float:
        """
        Score answer based on appropriate length
        
        Args:
            answer: Generated answer
            min_words: Minimum desirable word count
            max_words: Maximum desirable word count
            
        Returns:
            Length appropriateness score between 0 and 1
        """
        try:
            words = self._tokenize(answer)
            word_count = len(words)
            
            if word_count < min_words:
                return word_count / min_words
            elif word_count > max_words:
                return max(0, 1 - ((word_count - max_words) / max_words))
            else:
                return 1.0
                
        except Exception as e:
            self.logger.error(f"Error calculating length score: {str(e)}")
            return 0.0
    
    def evaluate_answer(self, question: str, answer: str, context: str, 
                       reference: str = None) -> Dict[str, float]:
        """
        Comprehensive evaluation of answer quality
        
        Args:
            question: User question
            answer: Generated answer
            context: Source context used
            reference: Optional reference answer for comparison
            
        Returns:
            Dictionary of evaluation metrics
        """
        metrics = {
            'semantic_similarity': self.calculate_semantic_similarity(question, answer, context),
            'length_score': self.calculate_answer_length_score(answer),
        }
        
        # Add BLEU and ROUGE if reference answer provided
        if reference:
            metrics['bleu_score'] = self.calculate_bleu(reference, answer)
            metrics['rouge_l'] = self.calculate_rouge_l(reference, answer)
        
        # Calculate overall quality score
        if reference:
            metrics['overall_score'] = (
                0.3 * metrics['semantic_similarity'] +
                0.3 * metrics['bleu_score'] +
                0.3 * metrics['rouge_l'] +
                0.1 * metrics['length_score']
            )
        else:
            metrics['overall_score'] = (
                0.6 * metrics['semantic_similarity'] +
                0.4 * metrics['length_score']
            )
        
        return metrics
    
    # Helper methods
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        # Handle multiple scripts
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text, re.UNICODE)
        return tokens
    
    def _get_ngrams(self, tokens: List[str], n: int) -> List[Tuple]:
        """Generate n-grams from tokens"""
        return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]
    
    def _lcs_length(self, seq1: List[str], seq2: List[str]) -> int:
        """Calculate longest common subsequence length"""
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        return dp[m][n]
