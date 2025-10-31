"""Language Service for BharatQA - Handles language detection and processing."""
import logging
from src.services.ai_service import AIService

class LanguageService:
    """Service for language detection and processing."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.ai_service = AIService()
    
    def detect_language(self, text: str) -> str:
        """
        Detect language of text content.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code ('en', 'hi', 'mr', 'te')
        """
        # First, do a quick check for strong script-based indicators
        # This is faster and more reliable for Marathi vs Hindi
        script_result = self._detect_language_by_script(text)
        
        # If script-based detection found strong indicators, trust it
        # Only use AI detection as a fallback or for ambiguous cases
        if script_result in ['mr', 'te']:
            # Marathi and Telugu are less likely to be confused, trust script detection
            return script_result
        
        # For Hindi/English or ambiguous cases, try AI detection
        try:
            detected = self.ai_service.detect_language_with_ai(text)
            if detected in ['en', 'hi', 'mr', 'te']:
                # If AI detected Marathi but script didn't, prefer AI (it might catch subtle patterns)
                if detected == 'mr':
                    return 'mr'
                # If script detected Marathi but AI says Hindi, prefer script (more reliable)
                elif script_result == 'mr' and detected == 'hi':
                    return 'mr'
                # Otherwise use AI result
                return detected
        except Exception as e:
            self.logger.debug(f"AI language detection failed: {e}")
        
        # Fallback to script-based detection
        return script_result
    
    def _detect_language_by_script(self, text: str) -> str:
        """Detect language based on script analysis."""
        try:
            # Count characters from different scripts (only count meaningful characters)
            devanagari_chars = [c for c in text if '\u0900' <= c <= '\u097F']
            devanagari_count = len(devanagari_chars)
            telugu_count = len([c for c in text if '\u0C00' <= c <= '\u0C7F'])
            english_count = len([c for c in text if 'a' <= c.lower() <= 'z'])
            
            # Count meaningful characters (ignore spaces and punctuation for ratio)
            meaningful_chars = devanagari_count + telugu_count + len([c for c in text if 'a' <= c.lower() <= 'z'])
            
            if meaningful_chars == 0:
                return 'en'
            
            # If we have Devanagari script, check language indicators first (before ratio check)
            if devanagari_count > 0:
                # Check for distinctive Marathi vs Hindi patterns immediately
                marathi_score = 0
                hindi_score = 0
                
                # Common Marathi words and patterns (high priority)
                marathi_indicators = [
                    'चे', 'चा', 'ची', 'च्या',  # Marathi genitive markers (very distinctive)
                    'काय',  # Marathi "what" (distinct from Hindi "क्या")
                    'कसे',  # Marathi "how"
                    'कोणते', 'कोणती', 'कोणता',  # Marathi "which"
                    'आहे', 'आहेत',  # Marathi "is/are"
                    'लागतो', 'लागते', 'लागली',  # Marathi "need/required"
                    'म्हणून',  # Marathi "therefore/because"
                    'पण',  # Marathi "but"
                    'म्हणजे',  # Marathi "means/that is"
                    '\u0923\u094d', '\u0933',  # Specific Marathi characters
                ]
                
                # Common Hindi words and patterns
                hindi_indicators = [
                    'क्या',  # Hindi "what" (different from Marathi "काय")
                    'कैसे',  # Hindi "how"
                    'कौन',  # Hindi "who"
                    'का', 'के', 'की',  # Hindi genitive markers
                    'है', 'हैं',  # Hindi "is/are"
                    'लगता', 'लगती',  # Hindi "need/required"
                    'तो', 'तोह',  # Hindi "so/then"
                    'लेकिन',  # Hindi "but"
                ]
                
                text_lower = text.lower()
                
                # Count Marathi indicators
                for indicator in marathi_indicators:
                    if indicator in text or indicator.lower() in text_lower:
                        marathi_score += 1
                        # Boost score for very distinctive Marathi markers
                        if indicator in ['चे', 'चा', 'ची', 'च्या', 'काय']:
                            marathi_score += 1
                
                # Count Hindi indicators
                for indicator in hindi_indicators:
                    if indicator in text or indicator.lower() in text_lower:
                        hindi_score += 1
                        # Boost score for very distinctive Hindi markers
                        if indicator in ['क्या', 'का', 'के', 'की']:
                            hindi_score += 1
                
                # Check for specific Marathi character patterns
                if '\u0923\u094d' in text or '\u0933' in text:
                    marathi_score += 3
                
                # Check for Marathi-specific transliteration patterns
                if 'चॅ' in text or 'ऑ' in text:
                    marathi_score += 2
                
                # If we have strong indicators, return immediately
                if marathi_score >= 2 and marathi_score > hindi_score:
                    return 'mr'
                elif hindi_score >= 2 and hindi_score > marathi_score:
                    return 'hi'
            
            # Determine primary script using ratio
            total_chars = devanagari_count + telugu_count + english_count
            if total_chars == 0:
                return 'en'
            
            if devanagari_count / total_chars > 0.2:  # Lower threshold since text may have English words
                # If we already checked above and didn't return, check scores again
                # (scores were already calculated above)
                if marathi_score > hindi_score:
                    return 'mr'
                elif hindi_score > marathi_score:
                    return 'hi'
                else:
                    # If scores are equal, check for specific Marathi words that are very distinctive
                    distinctive_marathi = ['चे', 'चा', 'ची', 'च्या', 'काय']
                    distinctive_hindi = ['क्या', 'का', 'के', 'की']
                    
                    marathi_distinct = sum(1 for word in distinctive_marathi if word in text)
                    hindi_distinct = sum(1 for word in distinctive_hindi if word in text)
                    
                    if marathi_distinct > hindi_distinct:
                        return 'mr'
                    elif hindi_distinct > marathi_distinct:
                        return 'hi'
                    else:
                        # Default to Hindi if unclear (most common case)
                        return 'hi'
            elif telugu_count / total_chars > 0.3:
                return 'te'
            else:
                return 'en'
                
        except Exception as e:
            self.logger.error(f"Error in script-based language detection: {e}")
            return 'en'
    
    def get_language_name(self, language_code: str) -> str:
        """Get full language name from code."""
        language_names = {
            'en': 'English',
            'hi': 'Hindi',
            'mr': 'Marathi',
            'te': 'Telugu'
        }
        return language_names.get(language_code, 'Unknown')