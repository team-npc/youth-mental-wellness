"""
Language Detection and Localization Support
Multi-language support for Indian youth mental wellness AI
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from langdetect import detect, LangDetectError

logger = logging.getLogger(__name__)

class SupportedLanguage(Enum):
    ENGLISH = "en"
    HINDI = "hi"
    BENGALI = "bn"
    TAMIL = "ta"
    TELUGU = "te"
    MARATHI = "mr"
    GUJARATI = "gu"
    KANNADA = "kn"
    MALAYALAM = "ml"
    PUNJABI = "pa"
    ODIA = "or"
    URDU = "ur"

@dataclass
class LanguageContext:
    """Language context for user interaction"""
    detected_language: SupportedLanguage
    confidence: float
    mixed_language: bool  # True if user mixes languages
    romanized_indian: bool  # True if Indian language written in Roman script
    cultural_markers: List[str]

class IndianLanguageDetector:
    """Detect and handle multiple Indian languages"""
    
    def __init__(self):
        self.language_patterns = self._load_language_patterns()
        self.cultural_expressions = self._load_cultural_expressions()
        self.romanized_patterns = self._load_romanized_patterns()
        
    def _load_language_patterns(self) -> Dict[SupportedLanguage, List[str]]:
        """Load language-specific patterns for detection"""
        return {
            SupportedLanguage.HINDI: [
                r'[अ-ह]', r'मैं', r'हूं', r'है', r'का', r'के', r'को', r'से', r'में', r'पर',
                r'यह', r'वह', r'क्या', r'कैसे', r'कब', r'कहां', r'क्यों', r'कौन'
            ],
            SupportedLanguage.BENGALI: [
                r'[অ-হ]', r'আমি', r'তুমি', r'সে', r'এই', r'সেই', r'কী', r'কেন', r'কোথায়', r'কখন'
            ],
            SupportedLanguage.TAMIL: [
                r'[அ-ஹ]', r'நான்', r'நீ', r'அவன்', r'அவள்', r'இது', r'அது', r'என்ன', r'எப்போது', r'எங்கே'
            ],
            SupportedLanguage.TELUGU: [
                r'[అ-హ]', r'నేను', r'నువ్వు', r'అతను', r'అది', r'ఇది', r'ఎప్పుడు', r'ఎక్కడ', r'ఎందుకు'
            ],
            # Add more patterns for other languages...
        }
    
    def _load_cultural_expressions(self) -> Dict[str, List[str]]:
        """Load cultural expressions across languages"""
        return {
            "family_terms": [
                # Hindi/Urdu
                "mummy", "papa", "maa", "baba", "didi", "bhai", "beta", "beti",
                "ammi", "abbu", "appa", "amma", "chacha", "chachi", "mama", "mami",
                # Bengali
                "ma", "baba", "dada", "didi", "mashima", "mesho",
                # Tamil
                "amma", "appa", "anna", "akka", "chitthi", "mama",
                # Telugu
                "amma", "nanna", "anna", "akka", "babai", "athha",
                # General terms
                "family", "ghar", "home", "relatives", "saath"
            ],
            
            "emotional_expressions": [
                # Hindi/Urdu romanized
                "pareshaan", "tension", "stress", "ghabrahat", "dar", "khushi", "udaas",
                "dukhi", "gussa", "naraz", "pareshan", "chinta", "fikar", "gamgeen",
                # Mixed expressions
                "feel kar raha hun", "samajh nahi aa raha", "kya karu", "help chahiye",
                "tension ho raha hai", "stress aa raha hai", "sad feel kar raha hun"
            ],
            
            "academic_terms": [
                "padhai", "exam", "result", "fail", "pass", "marks", "percentage",
                "admission", "college", "school", "teacher", "sir", "madam",
                "competition", "entrance", "jee", "neet", "boards", "10th", "12th"
            ],
            
            "social_expressions": [
                "dost", "friends", "yaar", "bro", "sis", "society", "log", "duniya",
                "shaadi", "marriage", "rishta", "relationship", "breakup", "pyaar",
                "ishq", "mohabbat", "dil", "meri jaan", "mere saath"
            ]
        }
    
    def _load_romanized_patterns(self) -> List[str]:
        """Patterns to detect romanized Indian languages"""
        return [
            # Common Hindi words in Roman script
            r'\b(main|mein|hai|hoon|kar|kya|kaise|kab|kahan|kyun|aur|ya|se|ko|ka|ke|ki)\b',
            r'\b(arre|yaar|bhai|dude|bhai|matlab|actually|basically|obviously)\b',
            r'\b(ghar|paisa|kaam|time|problem|situation|family|parents)\b',
            
            # Code-mixing patterns
            r'\b(feel\s+kar|think\s+kar|understand\s+nahi|samajh\s+nahi)\b',
            r'\b(tension\s+ho|stress\s+aa|problem\s+hai|issue\s+hai)\b',
            
            # Typical Hinglish sentence structures
            r'\b(mujhe\s+lagta\s+hai|muje\s+lagta\s+hai|muje\s+laga)\b',
            r'\b(kya\s+karu|kaise\s+karu|kya\s+hoga|kuch\s+nahi)\b'
        ]
    
    def detect_language(self, text: str) -> LanguageContext:
        """Detect language and cultural context from text"""
        try:
            # Primary language detection using langdetect
            detected_lang = detect(text)
            
            # Map to supported languages
            lang_mapping = {
                'en': SupportedLanguage.ENGLISH,
                'hi': SupportedLanguage.HINDI,
                'bn': SupportedLanguage.BENGALI,
                'ta': SupportedLanguage.TAMIL,
                'te': SupportedLanguage.TELUGU,
                'mr': SupportedLanguage.MARATHI,
                'gu': SupportedLanguage.GUJARATI,
                'kn': SupportedLanguage.KANNADA,
                'ml': SupportedLanguage.MALAYALAM,
                'pa': SupportedLanguage.PUNJABI,
                'ur': SupportedLanguage.URDU
            }
            
            primary_language = lang_mapping.get(detected_lang, SupportedLanguage.ENGLISH)
            confidence = 0.8  # Base confidence from langdetect
            
        except (LangDetectError, Exception):
            # Fallback to pattern-based detection
            primary_language = SupportedLanguage.ENGLISH
            confidence = 0.6
        
        # Check for romanized Indian languages
        romanized_indian = self._detect_romanized_indian(text)
        if romanized_indian and primary_language == SupportedLanguage.ENGLISH:
            primary_language = SupportedLanguage.HINDI  # Default to Hindi for romanized
            confidence = 0.7
        
        # Check for mixed language usage
        mixed_language = self._detect_mixed_language(text)
        
        # Extract cultural markers
        cultural_markers = self._extract_cultural_markers(text)
        
        return LanguageContext(
            detected_language=primary_language,
            confidence=confidence,
            mixed_language=mixed_language,
            romanized_indian=romanized_indian,
            cultural_markers=cultural_markers
        )
    
    def _detect_romanized_indian(self, text: str) -> bool:
        """Detect if text contains romanized Indian language"""
        text_lower = text.lower()
        
        for pattern in self.romanized_patterns:
            if re.search(pattern, text_lower):
                return True
        
        # Check for cultural expressions
        for expressions in self.cultural_expressions.values():
            for expr in expressions:
                if expr.lower() in text_lower:
                    return True
        
        return False
    
    def _detect_mixed_language(self, text: str) -> bool:
        """Detect if text mixes multiple languages"""
        text_lower = text.lower()
        
        # Check for common code-mixing patterns
        mixing_patterns = [
            r'(feel|think|understand|know|see|want|need|like|love)\s+(kar|nahi|hai|hoon|raha|rahe)',
            r'(main|mujhe|mere|mera|meri)\s+(feel|think|know|want|need|like|love)',
            r'(problem|issue|tension|stress|situation)\s+(hai|hoga|hua|ho)',
            r'(actually|basically|honestly|literally)\s+(main|mujhe|kya|hai)'
        ]
        
        for pattern in mixing_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def _extract_cultural_markers(self, text: str) -> List[str]:
        """Extract cultural context markers from text"""
        markers = []
        text_lower = text.lower()
        
        for context, expressions in self.cultural_expressions.items():
            for expr in expressions:
                if expr.lower() in text_lower:
                    markers.append(context)
                    break
        
        return list(set(markers))  # Remove duplicates

class LocalizedResponseGenerator:
    """Generate culturally appropriate responses in multiple languages"""
    
    def __init__(self):
        self.response_templates = self._load_response_templates()
        self.cultural_adaptations = self._load_cultural_adaptations()
    
    def _load_response_templates(self) -> Dict[SupportedLanguage, Dict[str, str]]:
        """Load localized response templates"""
        return {
            SupportedLanguage.ENGLISH: {
                "greeting": "Hello! I'm here to listen and support you. How are you feeling today?",
                "empathy": "I understand this must be difficult for you.",
                "crisis_support": "I'm very concerned about your safety. Please reach out for help immediately.",
                "encouragement": "You're taking a brave step by reaching out. I'm here to help.",
                "validation": "Your feelings are completely valid and understandable."
            },
            
            SupportedLanguage.HINDI: {
                "greeting": "नमस्ते! मैं यहाँ आपकी बात सुनने और सहायता करने के लिए हूँ। आज आप कैसा महसूस कर रहे हैं?",
                "empathy": "मैं समझ सकता हूँ कि यह आपके लिए कितना मुश्किल होगा।",
                "crisis_support": "मुझे आपकी सुरक्षा की बहुत चिंता है। कृपया तुरंत मदद लें।",
                "encouragement": "मदद मांगना बहुत साहस की बात है। मैं यहाँ आपकी मदद के लिए हूँ।",
                "validation": "आपकी भावनाएं बिल्कुल सही और समझने योग्य हैं।"
            }
            # Add more languages as needed
        }
    
    def _load_cultural_adaptations(self) -> Dict[str, Dict[str, str]]:
        """Load cultural adaptations for different contexts"""
        return {
            "family_pressure_response": {
                "english": "Family expectations can be overwhelming. Remember that your worth isn't defined by meeting every expectation.",
                "hinglish": "Family pressure samajh sakta hun. Yaad rakhiye, aapki value sirf expectations meet karne se nahi define hoti.",
                "hindi": "पारिवारिक दबाव समझ सकता हूँ। याद रखिए, आपकी कीमत सिर्फ अपेक्षाओं को पूरा करने से नहीं तय होती।"
            },
            
            "academic_stress_response": {
                "english": "Academic pressure is real in our education system. Your mental health is more important than grades.",
                "hinglish": "Padhai ka pressure real hai hamare system mein. Aapki mental health grades se zyada important hai.",
                "hindi": "हमारे शिक्षा प्रणाली में पढ़ाई का दबाव सच में होता है। आपकी मानसिक स्वास्थ्य अंकों से कहीं ज्यादा महत्वपूर्ण है।"
            },
            
            "social_anxiety_response": {
                "english": "Social situations can feel overwhelming. Start small - even greeting one person is progress.",
                "hinglish": "Social situations overwhelming feel kar sakte hain. Chota start karo - ek person ko greet karna bhi progress hai.",
                "hindi": "सामाजिक स्थितियां कभी-कभी भारी लग सकती हैं। छोटी शुरुआत करें - एक व्यक्ति को नमस्कार करना भी प्रगति है।"
            }
        }
    
    def adapt_response(
        self, 
        base_response: str, 
        language_context: LanguageContext,
        cultural_markers: List[str] = None
    ) -> str:
        """Adapt response based on language and cultural context"""
        
        # If mixed language or romanized, use Hinglish adaptations
        if language_context.mixed_language or language_context.romanized_indian:
            adapted_response = self._add_hinglish_elements(base_response)
        
        # Add cultural context adaptations
        if cultural_markers:
            adapted_response = self._add_cultural_adaptations(
                base_response, cultural_markers, language_context
            )
        else:
            adapted_response = base_response
        
        # Add language-appropriate expressions
        adapted_response = self._add_cultural_expressions(
            adapted_response, language_context
        )
        
        return adapted_response
    
    def _add_hinglish_elements(self, response: str) -> str:
        """Add Hinglish elements to make response more relatable"""
        
        # Common substitutions for Indian English users
        hinglish_adaptations = {
            "I understand": "Main samajh sakta hun",
            "How are you feeling": "Aap kaise feel kar rahe hain",
            "It's okay": "It's okay yaar, koi baat nahi",
            "You're not alone": "Aap akele nahi hain",
            "Take care": "Apna khayal rakhiye",
            "That sounds difficult": "Ye sunke lagta hai bohot mushkil hai",
            "I'm here for you": "Main aapke saath hun"
        }
        
        for english, hinglish in hinglish_adaptations.items():
            if english.lower() in response.lower():
                response = response.replace(english, hinglish)
        
        return response
    
    def _add_cultural_adaptations(
        self, 
        response: str, 
        cultural_markers: List[str],
        language_context: LanguageContext
    ) -> str:
        """Add cultural context-specific adaptations"""
        
        adaptations = []
        
        if "family_terms" in cultural_markers:
            if language_context.mixed_language:
                adaptations.append("Family ke saath jo bhi issues hain, wo normal hai. Har ghar mein hota hai.")
            else:
                adaptations.append("Family-related concerns are very common. Every household faces these challenges.")
        
        if "academic_terms" in cultural_markers:
            if language_context.mixed_language:
                adaptations.append("Padhai ka stress samjh aata hai - competition bahut hai, but aapki health first priority honi chahiye.")
            else:
                adaptations.append("Academic stress is very real in our competitive environment. Your wellbeing should be the top priority.")
        
        if "emotional_expressions" in cultural_markers:
            if language_context.mixed_language:
                adaptations.append("Jo feelings aa rahi hain, bilkul valid hain. Suppress mat kijiye.")
            else:
                adaptations.append("The emotions you're experiencing are completely valid. Please don't suppress them.")
        
        # Add adaptations to the response
        if adaptations:
            response += "\n\n" + " ".join(adaptations)
        
        return response
    
    def _add_cultural_expressions(self, response: str, language_context: LanguageContext) -> str:
        """Add culturally appropriate expressions and closings"""
        
        if language_context.mixed_language or language_context.romanized_indian:
            # Add Hinglish expressions
            if not any(expr in response.lower() for expr in ["beta", "yaar", "jaan"]):
                # Add appropriate terms of endearment
                if "take care" in response.lower():
                    response = response.replace("take care", "apna dhyan rakhiye")
                
                # Add supportive phrases
                response += "\n\nAap strong hain, aur main aapke saath hun. 💪"
        
        return response
    
    def get_crisis_resources_localized(self, language_context: LanguageContext) -> str:
        """Get crisis resources in appropriate language"""
        
        if language_context.detected_language == SupportedLanguage.HINDI or language_context.mixed_language:
            return """
            🆘 तत्काल सहायता उपलब्ध है:
            
            अगर आप suicide के बारे में सोच रहे हैं या self-harm करना चाहते हैं, तुरंत संपर्क करें:
            
            📞 Vandrevala Foundation: 1860-2662-345 / 1800-2333-330
            📞 AASRA: 022-27546669
            📞 Sneha: 044-24640050
            📞 Emergency: 102
            
            Yaad rakhiye: Aapki zindagi important hai. Help available hai. Aap akele nahi hain.
            """
        
        else:
            # Return English version
            return """
            🆘 IMMEDIATE HELP IS AVAILABLE:
            
            If you're having thoughts of suicide or self-harm, please reach out immediately:
            
            📞 Vandrevala Foundation: 1860-2662-345 / 1800-2333-330
            📞 AASRA: 022-27546669
            📞 Sneha: 044-24640050
            📞 Emergency: 102
            
            Remember: Your life has value. Help is available. You are not alone.
            """