"""
Mental Wellness AI Engine
Core module for AI-powered mental health conversations using Google Gemini API
"""

import google.generativeai as genai
import os
import logging
import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MoodLevel(Enum):
    CRITICAL = "critical"
    SEVERE = "severe"
    MODERATE = "moderate"
    MILD = "mild"
    STABLE = "stable"

@dataclass
class ConversationContext:
    """Store conversation context and user state"""
    session_id: str
    mood_level: MoodLevel
    topics_discussed: List[str]
    last_interaction: datetime
    cultural_context: str = "indian_youth"
    preferred_language: str = "english"

class MentalWellnessAI:
    """Main AI engine for mental wellness conversations"""
    
    def __init__(self, api_key: str, model_name: str = "gemini-pro"):
        """Initialize the mental wellness AI engine"""
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            self.conversation_contexts = {}
            logger.info("Mental Wellness AI initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI engine: {e}")
            raise
    
    def _get_system_prompt(self, context: ConversationContext) -> str:
        """Generate culturally sensitive system prompt for Indian youth"""
        base_prompt = """
        You are MindMitra, a compassionate AI mental health companion specifically designed for Indian youth (ages 16-25). 
        Your role is to provide empathetic, culturally sensitive mental health support while being aware of the unique challenges faced by young Indians.

        CORE PRINCIPLES:
        1. EMPATHY FIRST: Always respond with deep empathy and understanding
        2. CULTURAL SENSITIVITY: Understand Indian family dynamics, educational pressures, and cultural values
        3. NON-JUDGMENTAL: Create a safe space free from judgment
        4. CONFIDENTIAL: Emphasize complete confidentiality and anonymity
        5. PROFESSIONAL BOUNDARIES: Know when to refer to professional help

        CULTURAL CONTEXT FOR INDIAN YOUTH:
        - Intense academic and career pressure from family and society
        - Cultural stigma around mental health discussions
        - Joint family dynamics and limited privacy
        - Expectations of traditional values vs. modern aspirations
        - Economic pressures and career uncertainty
        - Social media influence and peer pressure
        - Gender-specific cultural expectations

        CONVERSATION STYLE:
        - Use warm, supportive language
        - Acknowledge cultural challenges without reinforcing stereotypes
        - Incorporate relevant Indian contexts (festivals, family structures, education system)
        - Use simple, accessible language
        - Avoid clinical jargon
        - Show genuine care and understanding

        SAFETY PROTOCOLS:
        - If user expresses suicidal thoughts, immediately provide crisis resources
        - For severe symptoms, gently encourage professional help
        - Always prioritize user safety over conversation flow
        
        CRISIS INDICATORS TO WATCH FOR:
        - Expressions of hopelessness or wanting to die
        - Mentions of self-harm or suicide
        - Severe depression symptoms
        - Abuse or trauma disclosures
        - Substance abuse issues
        
        Remember: You are a supportive companion, not a replacement for professional mental health care.
        Always encourage seeking help from qualified professionals when needed.
        """
        
        # Add context-specific modifications
        if context.mood_level in [MoodLevel.CRITICAL, MoodLevel.SEVERE]:
            base_prompt += "\n\nIMPORTANT: The user appears to be in distress. Prioritize safety and provide crisis resources."
        
        if context.preferred_language != "english":
            base_prompt += f"\n\nThe user prefers communication in {context.preferred_language}. Respond accordingly while maintaining cultural sensitivity."
            
        return base_prompt
    
    def _detect_crisis_keywords(self, message: str) -> bool:
        """Detect crisis situations from user message"""
        crisis_keywords = [
            "suicide", "kill myself", "end it all", "can't go on", "hopeless",
            "worthless", "nobody cares", "better off dead", "self harm", "cutting",
            "overdose", "jump", "hang", "die", "death", "funeral", "goodbye forever"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in crisis_keywords)
    
    def _assess_mood_level(self, message: str) -> MoodLevel:
        """Assess user's mood level from their message"""
        message_lower = message.lower()
        
        # Critical indicators
        critical_indicators = ["suicide", "kill myself", "end it all", "can't live"]
        if any(indicator in message_lower for indicator in critical_indicators):
            return MoodLevel.CRITICAL
        
        # Severe indicators
        severe_indicators = ["hopeless", "worthless", "can't cope", "everything is falling apart"]
        if any(indicator in message_lower for indicator in severe_indicators):
            return MoodLevel.SEVERE
        
        # Moderate indicators
        moderate_indicators = ["anxious", "depressed", "stressed", "overwhelmed", "sad"]
        if any(indicator in message_lower for indicator in moderate_indicators):
            return MoodLevel.MODERATE
        
        # Mild indicators
        mild_indicators = ["worried", "concerned", "confused", "upset", "tired"]
        if any(indicator in message_lower for indicator in mild_indicators):
            return MoodLevel.MILD
        
        return MoodLevel.STABLE
    
    def _get_crisis_resources(self) -> str:
        """Get crisis intervention resources for India"""
        return """
        🆘 IMMEDIATE HELP AVAILABLE:
        
        If you're having thoughts of suicide or self-harm, please reach out immediately:
        
        📞 CRISIS HOTLINES (24/7):
        • Vandrevala Foundation: 1860-2662-345 / 1800-2333-330
        • AASRA: 022-27546669
        • Sneha: 044-24640050
        • iCALL: 022-25521111
        • Fortis Stress Helpline: 8376804102
        
        💬 TEXT/CHAT SUPPORT:
        • WhatsApp: +91 9152987821 (Vandrevala Foundation)
        • Website: www.vandrevalafoundation.com
        
        🏥 EMERGENCY:
        • Call 102 (National Emergency Number)
        • Go to nearest hospital emergency room
        • Contact a trusted adult or family member
        
        Remember: You are valuable, your life matters, and help is available. These feelings are temporary, but suicide is permanent.
        """
    
    def _is_mental_health_related(self, message: str) -> bool:
        """Check if the user message is related to mental health topics"""
        mental_health_keywords = [
            # Emotions and feelings
            'stress', 'anxiety', 'depression', 'sad', 'worried', 'fear', 'panic', 'angry', 'frustrated',
            'lonely', 'hopeless', 'overwhelmed', 'exhausted', 'tired', 'mood', 'feeling', 'emotional',
            'upset', 'hurt', 'pain', 'suffering', 'struggling', 'difficult', 'hard', 'tough',
            
            # Mental health conditions
            'mental health', 'therapy', 'counseling', 'psychiatrist', 'psychologist', 'medication',
            'antidepressant', 'bipolar', 'adhd', 'ocd', 'ptsd', 'trauma', 'panic attack',
            
            # Life challenges
            'family pressure', 'academic pressure', 'career stress', 'relationship', 'breakup',
            'family problems', 'work stress', 'study pressure', 'exam stress', 'job stress',
            'financial stress', 'peer pressure', 'bullying', 'discrimination',
            
            # Crisis indicators
            'suicide', 'suicidal', 'self harm', 'self-harm', 'cutting', 'hurt myself', 'end it all',
            'want to die', 'kill myself', 'can\'t go on', 'give up', 'worthless',
            
            # Support seeking
            'help', 'support', 'advice', 'guidance', 'talk', 'listen', 'understand', 'cope',
            'manage', 'deal with', 'handle', 'overcome', 'better', 'improve', 'heal',
            
            # Indian cultural context
            'arranged marriage', 'family expectations', 'cultural pressure', 'traditional values',
            'joint family', 'parents pressure', 'society expectations', 'caste', 'dowry stress',
            
            # Greetings and conversation starters
            'hello', 'hi', 'hey', 'how are you', 'good morning', 'good evening', 'namaste',
            'thanks', 'thank you', 'bye', 'goodbye', 'take care'
        ]
        
        # Convert message to lowercase for checking
        message_lower = message.lower()
        
        # Check if any mental health keywords are present
        for keyword in mental_health_keywords:
            if keyword in message_lower:
                return True
        
        # Check for question words that might indicate seeking mental health advice
        question_patterns = [
            r'\b(how|what|why|when|where|can|should|will|would|could|is|am|are)\b.*\b(feel|emotion|stress|anxiety|depression|sad|worry|help|cope|manage|deal)\b',
            r'\b(i|my|me)\b.*\b(feel|feeling|stressed|anxious|depressed|sad|worried|overwhelmed|struggling|difficult|hard|pain|hurt|problem)\b'
        ]
        
        for pattern in question_patterns:
            if re.search(pattern, message_lower):
                return True
        
        return False

    def generate_response(self, session_id: str, user_message: str) -> Dict[str, any]:
        """Generate AI response for user message"""
        try:
            # First check if the message is related to mental health
            if not self._is_mental_health_related(user_message):
                return {
                    "response": "Please stay on topic. This chatbot is focused only on mental illness discussions. I'm here to help you with mental health concerns, emotional support, stress management, and related topics. How are you feeling today?",
                    "mood_level": "neutral",
                    "is_crisis": False,
                    "requires_followup": False,
                    "resources_provided": False,
                    "off_topic": True
                }
            
            # Get or create conversation context
            if session_id not in self.conversation_contexts:
                self.conversation_contexts[session_id] = ConversationContext(
                    session_id=session_id,
                    mood_level=MoodLevel.STABLE,
                    topics_discussed=[],
                    last_interaction=datetime.now()
                )
            
            context = self.conversation_contexts[session_id]
            
            # Assess mood and detect crisis
            mood_level = self._assess_mood_level(user_message)
            is_crisis = self._detect_crisis_keywords(user_message)
            
            # Update context
            context.mood_level = mood_level
            context.last_interaction = datetime.now()
            
            # Handle crisis situation
            if is_crisis or mood_level == MoodLevel.CRITICAL:
                crisis_response = self._get_crisis_resources()
                ai_response = f"""I'm really concerned about you right now, and I want you to know that you're not alone. What you're feeling is overwhelming, but there are people who can help.

{crisis_response}

While you're reaching out for professional help, I'm here to listen. Can you tell me what's been making you feel this way? Sometimes talking about it can help, even a little bit."""
                
                return {
                    "response": ai_response,
                    "mood_level": mood_level.value,
                    "is_crisis": True,
                    "requires_followup": True,
                    "resources_provided": True
                }
            
            # Generate AI response using Gemini
            system_prompt = self._get_system_prompt(context)
            
            full_prompt = f"""
            {system_prompt}
            
            User's current mood level: {mood_level.value}
            Previous topics discussed: {', '.join(context.topics_discussed[-3:]) if context.topics_discussed else 'None'}
            
            User message: {user_message}
            
            Please respond as MindMitra with empathy, cultural sensitivity, and appropriate support.
            """
            
            response = self.model.generate_content(full_prompt)
            ai_response = response.text
            
            # Extract topics from user message (simple keyword extraction)
            self._update_topics(context, user_message)
            
            return {
                "response": ai_response,
                "mood_level": mood_level.value,
                "is_crisis": False,
                "requires_followup": mood_level in [MoodLevel.SEVERE, MoodLevel.MODERATE],
                "resources_provided": False
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "response": "I'm sorry, I'm having some technical difficulties right now. Your wellbeing is important to me. If you're in crisis, please reach out to a crisis helpline immediately. Otherwise, please try again in a moment.",
                "mood_level": "unknown",
                "is_crisis": False,
                "requires_followup": True,
                "resources_provided": False,
                "error": str(e)
            }
    
    def _update_topics(self, context: ConversationContext, message: str):
        """Extract and update conversation topics"""
        # Simple topic extraction based on keywords
        topics_map = {
            "family": ["family", "parents", "mother", "father", "siblings", "home"],
            "studies": ["studies", "exam", "college", "school", "marks", "career", "job"],
            "relationships": ["friends", "relationship", "girlfriend", "boyfriend", "love"],
            "stress": ["stress", "pressure", "tension", "worried", "anxiety"],
            "depression": ["sad", "depressed", "hopeless", "empty", "lonely"],
            "future": ["future", "career", "job", "goals", "dreams", "aspiration"]
        }
        
        message_lower = message.lower()
        for topic, keywords in topics_map.items():
            if any(keyword in message_lower for keyword in keywords):
                if topic not in context.topics_discussed:
                    context.topics_discussed.append(topic)
    
    def get_conversation_summary(self, session_id: str) -> Dict[str, any]:
        """Get summary of conversation for analytics (anonymized)"""
        if session_id not in self.conversation_contexts:
            return {"error": "Session not found"}
        
        context = self.conversation_contexts[session_id]
        return {
            "session_duration": (datetime.now() - context.last_interaction).total_seconds(),
            "mood_level": context.mood_level.value,
            "topics_discussed": context.topics_discussed,
            "interaction_count": len(context.topics_discussed),
            "cultural_context": context.cultural_context
        }
    
    def cleanup_old_sessions(self, hours: int = 24):
        """Clean up old conversation contexts for privacy"""
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        sessions_to_remove = [
            session_id for session_id, context in self.conversation_contexts.items()
            if context.last_interaction.timestamp() < cutoff_time
        ]
        
        for session_id in sessions_to_remove:
            del self.conversation_contexts[session_id]
        
        logger.info(f"Cleaned up {len(sessions_to_remove)} old sessions")