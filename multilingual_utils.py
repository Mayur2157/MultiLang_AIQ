import logging
import re
from typing import Optional

class LanguageDetector:
    """Handles language detection for multilingual content"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def detect_language(self, text: str) -> str:
        """
        Detect the primary language of the text
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code (hi, mr, te, en)
        """
        try:
            # Clean text for analysis
            text_sample = self._clean_for_analysis(text)
            
            # Check for Devanagari script (Hindi/Marathi)
            devanagari_count = len(re.findall(r'[\u0900-\u097F]', text_sample))
            
            # Check for Telugu script
            telugu_count = len(re.findall(r'[\u0C00-\u0C7F]', text_sample))
            
            # Check for English/Latin script
            latin_count = len(re.findall(r'[a-zA-Z]', text_sample))
            
            total_chars = len(re.findall(r'\S', text_sample))  # Non-whitespace characters
            
            if total_chars == 0:
                return 'en'  # Default to English for empty content
            
            # Calculate percentages
            devanagari_percent = (devanagari_count / total_chars) * 100
            telugu_percent = (telugu_count / total_chars) * 100
            latin_percent = (latin_count / total_chars) * 100
            
            # Determine primary language
            if telugu_percent > 30:
                return 'te'
            elif devanagari_percent > 30:
                # Distinguish between Hindi and Marathi
                return self._distinguish_hindi_marathi(text_sample)
            elif latin_percent > 50:
                return 'en'
            else:
                # If no clear script dominance, try content-based detection
                return self._content_based_detection(text_sample)
                
        except Exception as e:
            self.logger.error(f"Error detecting language: {str(e)}")
            return 'en'  # Default to English on error
    
    def _clean_for_analysis(self, text: str) -> str:
        """
        Clean text for language analysis
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text sample
        """
        # Take a sample for analysis (first 2000 characters)
        sample = text[:2000]
        
        # Remove excessive whitespace and special characters for analysis
        sample = re.sub(r'\s+', ' ', sample)
        sample = sample.strip()
        
        return sample
    
    def _distinguish_hindi_marathi(self, text: str) -> str:
        """
        Distinguish between Hindi and Marathi using script patterns
        
        Args:
            text: Text in Devanagari script
            
        Returns:
            Language code (hi or mr)
        """
        # Marathi-specific characters and patterns
        marathi_chars = ['ळ', 'ऱ', 'ॅ', 'ऑ']  # Characters more common in Marathi
        marathi_words = [
            'आणि', 'असे', 'होते', 'काही', 'पण', 'तर', 'अशा', 'आहे', 'होणार', 'करणार', 
            'मध्ये', 'त्या', 'त्यांना', 'मला', 'तुला', 'त्याला', 'करत', 'येत', 'जात',
            'ते', 'हे', 'या', 'तो', 'ती', 'ज्या', 'कोण', 'काय', 'कसे', 'कधी', 'कुठे',
            'म्हणजे', 'मग', 'नंतर', 'आधी', 'बरे', 'छान', 'सांगा', 'विचारा', 'उत्तर'
        ]
        
        # Hindi-specific patterns
        hindi_words = [
            'और', 'है', 'था', 'कुछ', 'लेकिन', 'तो', 'ऐसा', 'होगा', 'करेगा', 'में', 
            'उस', 'उसको', 'मुझे', 'तुम्हें', 'उसे', 'कर', 'आ', 'जा', 'वह', 'यह', 
            'जो', 'कौन', 'क्या', 'कैसे', 'कब', 'कहाँ', 'यानी', 'फिर', 'बाद', 'पहले',
            'अच्छा', 'बताओ', 'पूछो', 'जवाब'
        ]
        
        marathi_score = 0
        hindi_score = 0
        
        # Check for Marathi-specific characters (higher weight)
        for char in marathi_chars:
            marathi_score += text.count(char) * 5
        
        # Check for common words (moderate weight)
        for word in marathi_words:
            marathi_score += text.count(word) * 2
        
        for word in hindi_words:
            hindi_score += text.count(word) * 2
        
        # Additional Marathi patterns
        marathi_patterns = ['आहे', 'होते', 'असते', 'करते', 'येते', 'जाते']
        for pattern in marathi_patterns:
            marathi_score += text.count(pattern) * 3
        
        # Additional Hindi patterns  
        hindi_patterns = ['है', 'था', 'करता', 'आता', 'जाता']
        for pattern in hindi_patterns:
            hindi_score += text.count(pattern) * 3
        
        # Return Marathi if score is higher, or if there's a tie but some Marathi indicators
        if marathi_score > hindi_score:
            return 'mr'
        elif hindi_score > marathi_score:
            return 'hi'
        else:
            # If scores are equal, check for any Marathi-specific characters
            for char in marathi_chars:
                if char in text:
                    return 'mr'
            return 'hi'  # Default to Hindi if no clear distinction
    
    def _content_based_detection(self, text: str) -> str:
        """
        Fallback content-based language detection
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code
        """
        # Enhanced keyword-based detection as fallback
        hindi_keywords = [
            'है', 'का', 'की', 'को', 'में', 'से', 'और', 'यह', 'वह', 'होगा', 'था', 
            'करता', 'करेगा', 'आता', 'जाता', 'वाला', 'वाली', 'हूँ', 'हैं', 'थे'
        ]
        marathi_keywords = [
            'आहे', 'चा', 'ची', 'ला', 'मध्ये', 'पासून', 'आणि', 'हे', 'ते', 'होणार',
            'होते', 'करते', 'करणार', 'येते', 'जाते', 'वाला', 'वाली', 'आहोत', 'आहेत', 'होते'
        ]
        telugu_keywords = ['ఉంది', 'ఒక', 'అది', 'ఈ', 'లో', 'నుండి', 'మరియు']
        
        # Count with weighted scoring
        hindi_count = sum(text.count(word) * 2 for word in hindi_keywords)
        marathi_count = sum(text.count(word) * 2 for word in marathi_keywords)
        telugu_count = sum(text.count(word) * 2 for word in telugu_keywords)
        
        # Check for Marathi-specific characters
        marathi_chars = ['ळ', 'ऱ', 'ॅ', 'ऑ']
        for char in marathi_chars:
            marathi_count += text.count(char) * 5
        
        if telugu_count > 0:
            return 'te'
        elif marathi_count > hindi_count:
            return 'mr'
        elif hindi_count > marathi_count:
            return 'hi'
        else:
            # If equal, check for any Marathi-specific characters
            for char in marathi_chars:
                if char in text:
                    return 'mr'
            return 'en'
    
    def is_supported_language(self, language_code: str) -> bool:
        """
        Check if the language is supported by the system
        
        Args:
            language_code: Language code to check
            
        Returns:
            True if supported, False otherwise
        """
        supported_languages = ['hi', 'mr', 'te', 'en']
        return language_code in supported_languages
    
    def get_language_name(self, language_code: str) -> str:
        """
        Get the full name of the language from its code
        
        Args:
            language_code: Language code
            
        Returns:
            Full language name
        """
        language_names = {
            'hi': 'Hindi (हिंदी)',
            'mr': 'Marathi (मराठी)',
            'te': 'Telugu (తెలుగు)',
            'en': 'English'
        }
        
        return language_names.get(language_code, 'Unknown')
