"""
Emotion Detection and Analysis Module
Advanced sentiment analysis and emotion detection for mental wellness AI
"""

import re
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime
from textblob import TextBlob
from collections import Counter

logger = logging.getLogger(__name__)

class EmotionType(Enum):
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    ANXIETY = "anxiety"
    HOPE = "hope"
    LONELINESS = "loneliness"
    CONFUSION = "confusion"
    GUILT = "guilt"
    SHAME = "shame"
    OVERWHELM = "overwhelm"
    NUMBNESS = "numbness"

class IntensityLevel(Enum):
    LOW = 1
    MODERATE = 2
    HIGH = 3
    SEVERE = 4

@dataclass
class EmotionAnalysis:
    """Comprehensive emotion analysis result"""
    primary_emotion: EmotionType
    intensity: IntensityLevel
    confidence: float
    secondary_emotions: List[Tuple[EmotionType, float]]
    sentiment_score: float  # -1 to 1
    crisis_indicators: List[str]
    cultural_context_markers: List[str]
    suggested_response_tone: str

class IndianYouthEmotionDetector:
    """Specialized emotion detection for Indian youth context"""
    
    def __init__(self):
        self.emotion_keywords = self._load_emotion_keywords()
        self.cultural_markers = self._load_cultural_markers()
        self.crisis_patterns = self._load_crisis_patterns()
        
    def _load_emotion_keywords(self) -> Dict[EmotionType, List[str]]:
        """Load emotion-specific keywords including Indian context"""
        return {
            EmotionType.JOY: [
                "happy", "excited", "good", "great", "amazing", "wonderful", "fantastic",
                "pleased", "content", "satisfied", "peaceful", "blessed", "grateful",
                "khushi", "achha", "bahut badiya", "mast", "perfect"
            ],
            EmotionType.SADNESS: [
                "sad", "depressed", "down", "low", "upset", "unhappy", "miserable",
                "heartbroken", "devastated", "crying", "tears", "empty", "hollow",
                "dukhi", "pareshaan", "udaas", "gham", "rona"
            ],
            EmotionType.ANGER: [
                "angry", "mad", "furious", "frustrated", "irritated", "annoyed",
                "pissed", "rage", "hate", "disgusted", "fed up", "sick of",
                "gussa", "naraz", "krodh", "pareshan", "tang"
            ],
            EmotionType.FEAR: [
                "scared", "afraid", "frightened", "terrified", "worried", "nervous",
                "panic", "anxious", "fearful", "dread", "phobia", "paranoid",
                "dar", "ghabra", "chinta", "pareshani", "bhay"
            ],
            EmotionType.ANXIETY: [
                "anxious", "worried", "stressed", "tense", "nervous", "restless",
                "overwhelmed", "pressure", "burden", "tension", "panic", "overthinking",
                "pareshaan", "tension", "stress", "ghabrahat", "bechaini"
            ],
            EmotionType.LONELINESS: [
                "lonely", "alone", "isolated", "abandoned", "disconnected", "empty",
                "nobody", "no friends", "left out", "excluded", "solo", "akela",
                "tanha", "nirash", "koi nahi", "akele"
            ],
            EmotionType.CONFUSION: [
                "confused", "lost", "don't know", "unclear", "mixed up", "puzzled",
                "uncertain", "doubtful", "torn", "conflicted", "dilemma",
                "samajh nahi aa raha", "confuse", "pata nahi", "kya karu"
            ],
            EmotionType.GUILT: [
                "guilty", "ashamed", "regret", "sorry", "fault", "blame", "wrong",
                "shouldn't have", "feel bad", "disappointed", "let down",
                "galti", "sharam", "pachtawa", "gunah", "kasoor"
            ],
            EmotionType.OVERWHELM: [
                "overwhelmed", "too much", "can't handle", "breaking point", "drowning",
                "suffocating", "crushing", "buried", "swamped", "overloaded",
                "sambhal nahi paa raha", "bahut zyada", "load", "pressure"
            ],
            EmotionType.NUMBNESS: [
                "numb", "empty", "nothing", "blank", "void", "emotionless",
                "disconnected", "robotic", "mechanical", "hollow", "dead inside",
                "kuch feel nahi hota", "sab khaali", "sun", "behas"
            ]
        }
    
    def _load_cultural_markers(self) -> Dict[str, List[str]]:
        """Load cultural context markers specific to Indian youth"""
        return {
            "family_pressure": [
                "parents", "family", "expectations", "disappoint", "compare",
                "relatives", "society", "log kya kahenge", "respect", "honor",
                "mummy papa", "ghar wale", "relatives", "comparison", "sharma ji ka beta"
            ],
            "academic_stress": [
                "exams", "studies", "marks", "percentage", "rank", "competition",
                "entrance", "jee", "neet", "board", "result", "failure", "topper",
                "padhai", "exam", "result", "fail", "pass", "college", "admission"
            ],
            "career_anxiety": [
                "job", "career", "future", "placement", "interview", "salary",
                "unemployment", "recession", "layoffs", "coding", "engineering",
                "doctor", "naukri", "kamyabi", "safalta", "future", "settled"
            ],
            "social_pressure": [
                "friends", "social media", "instagram", "facebook", "likes", "followers",
                "fomo", "peer pressure", "fitting in", "popularity", "rejection",
                "dost", "society", "status", "image", "reputation"
            ],
            "relationship_stress": [
                "love", "relationship", "breakup", "girlfriend", "boyfriend",
                "marriage", "arranged", "rejection", "heartbreak", "dating",
                "pyaar", "ishq", "dil", "mohabbat", "rishta", "shaadi"
            ]
        }
    
    def _load_crisis_patterns(self) -> List[str]:
        """Load crisis detection patterns"""
        return [
            r"want to die|wish I was dead|better off dead",
            r"kill myself|suicide|end it all|can't go on",
            r"nobody cares|worthless|burden|mistake",
            r"cut myself|self harm|hurt myself",
            r"overdose|pills|jump|hang",
            r"goodbye|final message|last time",
            r"mar jaana|khatam|zindagi se tang|jeena nahi chahta"
        ]
    
    def analyze_emotion(self, text: str, conversation_history: List[str] = None) -> EmotionAnalysis:
        """Comprehensive emotion analysis of user input"""
        try:
            # Basic sentiment analysis
            blob = TextBlob(text)
            sentiment_score = blob.sentiment.polarity
            
            # Detect emotions based on keywords
            emotion_scores = self._calculate_emotion_scores(text)
            
            # Find primary emotion
            primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0] if emotion_scores else EmotionType.CONFUSION
            primary_score = emotion_scores.get(primary_emotion, 0.0)
            
            # Calculate intensity
            intensity = self._calculate_intensity(text, primary_score, sentiment_score)
            
            # Find secondary emotions
            secondary_emotions = [
                (emotion, score) for emotion, score in emotion_scores.items()
                if emotion != primary_emotion and score > 0.3
            ]
            secondary_emotions.sort(key=lambda x: x[1], reverse=True)
            secondary_emotions = secondary_emotions[:2]  # Top 2 secondary emotions
            
            # Detect crisis indicators
            crisis_indicators = self._detect_crisis_indicators(text)
            
            # Detect cultural context markers
            cultural_markers = self._detect_cultural_markers(text)
            
            # Suggest response tone
            response_tone = self._suggest_response_tone(primary_emotion, intensity, crisis_indicators)
            
            # Calculate confidence
            confidence = self._calculate_confidence(emotion_scores, sentiment_score)
            
            return EmotionAnalysis(
                primary_emotion=primary_emotion,
                intensity=intensity,
                confidence=confidence,
                secondary_emotions=secondary_emotions,
                sentiment_score=sentiment_score,
                crisis_indicators=crisis_indicators,
                cultural_context_markers=cultural_markers,
                suggested_response_tone=response_tone
            )
            
        except Exception as e:
            logger.error(f"Error in emotion analysis: {e}")
            # Return safe default
            return EmotionAnalysis(
                primary_emotion=EmotionType.CONFUSION,
                intensity=IntensityLevel.MODERATE,
                confidence=0.5,
                secondary_emotions=[],
                sentiment_score=0.0,
                crisis_indicators=[],
                cultural_context_markers=[],
                suggested_response_tone="supportive"
            )
    
    def _calculate_emotion_scores(self, text: str) -> Dict[EmotionType, float]:
        """Calculate scores for each emotion based on keyword matching"""
        text_lower = text.lower()
        emotion_scores = {}
        
        for emotion, keywords in self.emotion_keywords.items():
            score = 0.0
            for keyword in keywords:
                if keyword in text_lower:
                    # Weight longer keywords more heavily
                    weight = len(keyword.split()) * 0.3 + 0.7
                    score += weight
            
            # Normalize score
            if score > 0:
                emotion_scores[emotion] = min(score / len(keywords), 1.0)
        
        return emotion_scores
    
    def _calculate_intensity(self, text: str, emotion_score: float, sentiment_score: float) -> IntensityLevel:
        """Calculate emotion intensity"""
        text_lower = text.lower()
        
        # Intensity modifiers
        high_intensity_words = [
            "extremely", "very", "really", "so", "too", "completely", "totally",
            "absolutely", "utterly", "severely", "deeply", "intensely",
            "bahut", "bahut hi", "bilkul", "poora", "ekdam"
        ]
        
        moderate_intensity_words = [
            "quite", "somewhat", "fairly", "rather", "pretty", "kind of",
            "thoda", "kuch", "kaafi"
        ]
        
        # Base intensity from emotion score
        base_intensity = emotion_score
        
        # Adjust for intensity modifiers
        for word in high_intensity_words:
            if word in text_lower:
                base_intensity += 0.3
        
        for word in moderate_intensity_words:
            if word in text_lower:
                base_intensity += 0.1
        
        # Adjust for sentiment extremes
        if abs(sentiment_score) > 0.7:
            base_intensity += 0.2
        
        # Check for repetition (indicates intensity)
        words = text_lower.split()
        if len(set(words)) < len(words) * 0.8:  # Repetitive text
            base_intensity += 0.1
        
        # Map to intensity levels
        if base_intensity >= 0.8:
            return IntensityLevel.SEVERE
        elif base_intensity >= 0.6:
            return IntensityLevel.HIGH
        elif base_intensity >= 0.3:
            return IntensityLevel.MODERATE
        else:
            return IntensityLevel.LOW
    
    def _detect_crisis_indicators(self, text: str) -> List[str]:
        """Detect crisis-related indicators in the text"""
        crisis_indicators = []
        text_lower = text.lower()
        
        for pattern in self.crisis_patterns:
            if re.search(pattern, text_lower):
                crisis_indicators.append(pattern)
        
        return crisis_indicators
    
    def _detect_cultural_markers(self, text: str) -> List[str]:
        """Detect cultural context markers"""
        cultural_markers = []
        text_lower = text.lower()
        
        for context, keywords in self.cultural_markers.items():
            for keyword in keywords:
                if keyword in text_lower:
                    cultural_markers.append(context)
                    break
        
        return list(set(cultural_markers))  # Remove duplicates
    
    def _suggest_response_tone(self, emotion: EmotionType, intensity: IntensityLevel, crisis_indicators: List[str]) -> str:
        """Suggest appropriate response tone based on analysis"""
        if crisis_indicators:
            return "crisis_supportive"
        
        if intensity == IntensityLevel.SEVERE:
            return "urgent_care"
        
        tone_map = {
            EmotionType.JOY: "celebratory" if intensity.value > 2 else "positive_reinforcement",
            EmotionType.SADNESS: "gentle_comfort" if intensity.value > 2 else "supportive",
            EmotionType.ANGER: "calm_validation" if intensity.value > 2 else "understanding",
            EmotionType.FEAR: "reassuring" if intensity.value > 2 else "confidence_building",
            EmotionType.ANXIETY: "calming" if intensity.value > 2 else "practical_support",
            EmotionType.LONELINESS: "warm_connection" if intensity.value > 2 else "companionship",
            EmotionType.CONFUSION: "clarifying_guidance",
            EmotionType.GUILT: "gentle_reframing",
            EmotionType.OVERWHELM: "step_by_step_support",
            EmotionType.NUMBNESS: "gentle_engagement"
        }
        
        return tone_map.get(emotion, "supportive")
    
    def _calculate_confidence(self, emotion_scores: Dict[EmotionType, float], sentiment_score: float) -> float:
        """Calculate confidence in the emotion analysis"""
        if not emotion_scores:
            return 0.3
        
        # Higher confidence if there's a clear dominant emotion
        max_score = max(emotion_scores.values())
        score_variance = max_score - (sum(emotion_scores.values()) - max_score) / max(len(emotion_scores) - 1, 1)
        
        # Base confidence from max score
        confidence = max_score * 0.7
        
        # Bonus for clear dominance
        if score_variance > 0.3:
            confidence += 0.2
        
        # Bonus for strong sentiment alignment
        if abs(sentiment_score) > 0.5:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def get_emotion_trends(self, emotion_history: List[EmotionAnalysis]) -> Dict[str, any]:
        """Analyze emotion trends over conversation history"""
        if not emotion_history:
            return {"trend": "insufficient_data"}
        
        # Extract primary emotions
        emotions = [analysis.primary_emotion for analysis in emotion_history]
        emotion_counts = Counter(emotions)
        
        # Calculate trend
        recent_emotions = emotions[-3:] if len(emotions) >= 3 else emotions
        
        # Intensity trend
        intensities = [analysis.intensity.value for analysis in emotion_history]
        
        trend_analysis = {
            "dominant_emotion": emotion_counts.most_common(1)[0][0].value,
            "emotion_variety": len(set(emotions)),
            "recent_trend": [e.value for e in recent_emotions],
            "intensity_trend": "increasing" if len(intensities) >= 2 and intensities[-1] > intensities[0] else "stable",
            "crisis_frequency": sum(1 for analysis in emotion_history if analysis.crisis_indicators),
            "cultural_themes": self._analyze_cultural_themes(emotion_history)
        }
        
        return trend_analysis
    
    def _analyze_cultural_themes(self, emotion_history: List[EmotionAnalysis]) -> List[str]:
        """Analyze recurring cultural themes"""
        all_cultural_markers = []
        for analysis in emotion_history:
            all_cultural_markers.extend(analysis.cultural_context_markers)
        
        cultural_counts = Counter(all_cultural_markers)
        return [theme for theme, count in cultural_counts.most_common(3) if count >= 2]