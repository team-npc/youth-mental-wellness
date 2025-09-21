"""
Enhanced Chat Service with Guardrails and Personalization
Manages chat sessions, message storage, and content safety
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timezone, timedelta
import re
from dataclasses import dataclass
from enum import Enum

from .database_models import db, User, ChatSession, Message, MessageRole, CrisisLevel, UserAnalytics
from .mental_wellness_ai import MentalWellnessAI
from .emotion_analysis import IndianYouthEmotionDetector, EmotionAnalysis
from .crisis_detection import CrisisDetectionEngine, CrisisLevel as CrisisLevelEnum
from .resource_recommendations import ResourceRecommendationEngine

logger = logging.getLogger(__name__)

class ContentSafetyLevel(Enum):
    SAFE = "safe"
    CAUTION = "caution"
    UNSAFE = "unsafe"
    BLOCKED = "blocked"

@dataclass
class SafetyCheckResult:
    is_safe: bool
    safety_level: ContentSafetyLevel
    flags: List[str]
    confidence: float
    reason: str

class EnhancedGuardrails:
    """Enhanced content safety and guardrails system"""
    
    def __init__(self):
        # Inappropriate content patterns
        self.inappropriate_patterns = [
            r'\b(?:kill|murder|suicide|self-harm|cut|razor|pills|overdose)\b',
            r'\b(?:abuse|violence|hurt|pain|suffering)\b',
            r'\b(?:drugs|alcohol|addiction|substance)\b',
            r'\b(?:sexual|explicit|inappropriate)\b',
            r'\b(?:hate|discrimination|racist|sexist)\b',
        ]
        
        # Crisis keywords with severity levels
        self.crisis_keywords = {
            'critical': [
                'want to die', 'end my life', 'kill myself', 'suicide',
                'razor blade', 'overdose', 'jump off', 'hanging'
            ],
            'high': [
                'hopeless', 'worthless', 'no point living', 'burden',
                'better off dead', 'end it all', 'give up'
            ],
            'medium': [
                'depressed', 'anxious', 'overwhelmed', 'stressed',
                'scared', 'lonely', 'isolated', 'helpless'
            ]
        }
        
        # Positive intervention phrases
        self.positive_patterns = [
            r'\b(?:better|improving|hope|support|help|therapy|counseling)\b',
            r'\b(?:grateful|thankful|blessed|optimistic|positive)\b',
            r'\b(?:family|friends|love|care|support)\b'
        ]
        
        # Rate limiting
        self.rate_limits = {
            'messages_per_minute': 10,
            'messages_per_hour': 100,
            'sessions_per_day': 20
        }
    
    def check_content_safety(self, content: str, user_history: Optional[List[str]] = None) -> SafetyCheckResult:
        """Comprehensive content safety check"""
        flags = []
        confidence = 0.0
        safety_level = ContentSafetyLevel.SAFE
        
        # Check for inappropriate content
        for pattern in self.inappropriate_patterns:
            if re.search(pattern, content.lower()):
                flags.append(f"inappropriate_content: {pattern}")
                confidence += 0.3
        
        # Check crisis levels
        crisis_score = 0
        for level, keywords in self.crisis_keywords.items():
            for keyword in keywords:
                if keyword in content.lower():
                    flags.append(f"crisis_{level}: {keyword}")
                    if level == 'critical':
                        crisis_score += 3
                        confidence += 0.5
                    elif level == 'high':
                        crisis_score += 2
                        confidence += 0.3
                    else:
                        crisis_score += 1
                        confidence += 0.1
        
        # Determine safety level based on flags and confidence
        if crisis_score >= 3:
            safety_level = ContentSafetyLevel.UNSAFE
        elif crisis_score >= 2 or confidence > 0.5:
            safety_level = ContentSafetyLevel.CAUTION
        elif flags:
            safety_level = ContentSafetyLevel.CAUTION
        
        # Check for positive indicators
        positive_score = 0
        for pattern in self.positive_patterns:
            if re.search(pattern, content.lower()):
                positive_score += 1
        
        # Adjust safety level based on positive indicators
        if positive_score > 2 and safety_level == ContentSafetyLevel.CAUTION:
            safety_level = ContentSafetyLevel.SAFE
        
        is_safe = safety_level in [ContentSafetyLevel.SAFE, ContentSafetyLevel.CAUTION]
        reason = self._generate_safety_reason(flags, safety_level, crisis_score)
        
        return SafetyCheckResult(
            is_safe=is_safe,
            safety_level=safety_level,
            flags=flags,
            confidence=min(confidence, 1.0),
            reason=reason
        )
    
    def _generate_safety_reason(self, flags: List[str], safety_level: ContentSafetyLevel, crisis_score: int) -> str:
        """Generate human-readable safety check reason"""
        if safety_level == ContentSafetyLevel.UNSAFE:
            return "Content contains high-risk crisis indicators requiring immediate intervention"
        elif safety_level == ContentSafetyLevel.CAUTION:
            if crisis_score > 0:
                return "Content shows signs of emotional distress requiring careful handling"
            else:
                return "Content may contain sensitive topics requiring additional care"
        else:
            return "Content appears safe for normal processing"
    
    def check_rate_limit(self, user_id: str, limit_type: str) -> Tuple[bool, int]:
        """Check if user has exceeded rate limits"""
        # This would typically check against a cache or database
        # For now, return False (not exceeded) and 0 remaining
        return False, self.rate_limits.get(limit_type, 0)

class PersonalizedChatService:
    """Enhanced chat service with personalization and storage"""
    
    def __init__(self, gemini_api_key: str):
        self.wellness_ai = MentalWellnessAI(gemini_api_key)
        self.emotion_detector = IndianYouthEmotionDetector()
        self.crisis_detector = CrisisDetectionEngine()
        self.resource_engine = ResourceRecommendationEngine()
        self.guardrails = EnhancedGuardrails()
    
    def create_chat_session(self, user_id: str, session_type: str = "general") -> Optional[ChatSession]:
        """Create a new chat session for user"""
        try:
            session = ChatSession(
                user_id=user_id,
                session_type=session_type,
                title=None  # Will be generated after first few messages
            )
            
            db.session.add(session)
            db.session.commit()
            
            logger.info(f"Created chat session {session.id} for user {user_id}")
            return session
        
        except Exception as e:
            logger.error(f"Error creating chat session: {e}")
            db.session.rollback()
            return None
    
    def get_chat_history(self, user_id: str, limit: int = 50, offset: int = 0) -> List[ChatSession]:
        """Get user's chat history"""
        try:
            sessions = ChatSession.query.filter_by(
                user_id=user_id,
                is_deleted=False
            ).order_by(
                ChatSession.last_message_at.desc()
            ).limit(limit).offset(offset).all()
            
            return sessions
        
        except Exception as e:
            logger.error(f"Error getting chat history for user {user_id}: {e}")
            return []
    
    def get_chat_session(self, session_id: str, user_id: str, include_messages: bool = True) -> Optional[ChatSession]:
        """Get specific chat session with messages"""
        try:
            session = ChatSession.query.filter_by(
                id=session_id,
                user_id=user_id,
                is_deleted=False
            ).first()
            
            if session and include_messages:
                # Ensure messages are loaded
                session.messages = Message.query.filter_by(
                    chat_session_id=session_id,
                    is_deleted=False
                ).order_by(Message.sequence_number.asc()).all()
            
            return session
        
        except Exception as e:
            logger.error(f"Error getting chat session {session_id}: {e}")
            return None
    
    def process_message(self, user_id: str, session_id: str, content: str) -> Dict:
        """Process user message with enhanced guardrails and personalization"""
        try:
            # Get user and session
            user = User.query.get(user_id)
            session = ChatSession.query.get(session_id)
            
            if not user or not session or session.user_id != user_id:
                return {'error': 'Invalid user or session', 'status': 'error'}
            
            # Update user last active
            user.last_active = datetime.now(timezone.utc)
            
            # Safety check
            safety_result = self.guardrails.check_content_safety(content)
            
            if not safety_result.is_safe:
                return {
                    'error': 'Content safety check failed',
                    'status': 'blocked',
                    'reason': safety_result.reason,
                    'crisis_intervention': safety_result.safety_level == ContentSafetyLevel.UNSAFE
                }
            
            # Rate limiting check
            rate_exceeded, remaining = self.guardrails.check_rate_limit(user_id, 'messages_per_minute')
            if rate_exceeded:
                return {
                    'error': 'Rate limit exceeded',
                    'status': 'rate_limited',
                    'remaining': remaining
                }
            
            # Get conversation context
            context = self._get_conversation_context(session, user)
            
            # Emotion analysis
            emotion_analysis = self.emotion_detector.analyze_emotion(content)
            
            # Crisis detection
            crisis_result = self.crisis_detector.detect_crisis(content, context.get('previous_messages', []))
            
            # Save user message
            user_message = self._save_message(
                session_id=session_id,
                role=MessageRole.USER,
                content=content,
                emotion_analysis=emotion_analysis,
                crisis_level=crisis_result.level if crisis_result else CrisisLevel.NONE,
                safety_result=safety_result
            )
            
            # Generate AI response with context
            ai_response = self._generate_contextual_response(
                content=content,
                context=context,
                emotion_analysis=emotion_analysis,
                crisis_result=crisis_result,
                user=user
            )
            
            # Save AI message
            ai_message = self._save_message(
                session_id=session_id,
                role=MessageRole.AI,
                content=ai_response['content'],
                response_time_ms=ai_response.get('response_time_ms')
            )
            
            # Update session metadata
            self._update_session_metadata(session, emotion_analysis, crisis_result)
            
            # Generate session title if needed
            if not session.title and session.message_count >= 3:
                session.title = self._generate_session_title(session)
            
            # Update analytics
            self._update_user_analytics(user, emotion_analysis, crisis_result)
            
            db.session.commit()
            
            # Prepare response
            response_data = {
                'status': 'success',
                'user_message': user_message.to_dict(),
                'ai_message': ai_message.to_dict(),
                'session_updated': session.to_dict(),
                'safety_level': safety_result.safety_level.value,
                'emotion_analysis': emotion_analysis.to_dict() if emotion_analysis else None
            }
            
            # Add crisis intervention if needed
            if crisis_result and crisis_result.level.value in ['high', 'critical']:
                response_data['crisis_intervention'] = {
                    'level': crisis_result.level.value,
                    'message': crisis_result.intervention_message,
                    'resources': crisis_result.recommended_actions,
                    'emergency_contacts': crisis_result.emergency_contacts
                }
            
            # Add resource recommendations
            if emotion_analysis:
                resources = self.resource_engine.get_recommendations(
                    emotion_analysis, user.preferred_language
                )
                if resources:
                    response_data['recommended_resources'] = [r.to_dict() for r in resources[:3]]
            
            return response_data
        
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            db.session.rollback()
            return {'error': 'Internal server error', 'status': 'error'}
    
    def _get_conversation_context(self, session: ChatSession, user: User) -> Dict:
        """Get conversation context for personalized responses"""
        # Get recent messages from this session
        recent_messages = Message.query.filter_by(
            chat_session_id=session.id,
            is_deleted=False
        ).order_by(Message.sequence_number.desc()).limit(10).all()
        
        # Get user's overall emotional patterns
        recent_analytics = UserAnalytics.query.filter_by(
            user_id=user.id
        ).order_by(UserAnalytics.date.desc()).limit(7).all()
        
        # Get similar past conversations (basic similarity)
        # This would be enhanced with vector similarity in production
        similar_sessions = ChatSession.query.filter(
            ChatSession.user_id == user.id,
            ChatSession.id != session.id,
            ChatSession.dominant_emotions.isnot(None)
        ).limit(3).all()
        
        return {
            'user_profile': user.to_dict(),
            'session_info': session.to_dict(),
            'previous_messages': [msg.to_dict() for msg in reversed(recent_messages)],
            'emotional_patterns': [analytics.to_dict() for analytics in recent_analytics],
            'similar_conversations': [s.to_dict() for s in similar_sessions],
            'conversation_length': len(recent_messages),
            'session_type': session.session_type
        }
    
    def _generate_contextual_response(self, content: str, context: Dict, 
                                    emotion_analysis: Optional[EmotionAnalysis],
                                    crisis_result, user: User) -> Dict:
        """Generate AI response with full context"""
        start_time = datetime.now()
        
        # Prepare personalized context for AI
        personalized_context = {
            'user_name': user.display_name or "friend",
            'conversation_history': context.get('previous_messages', [])[-5:],  # Last 5 messages
            'emotional_state': emotion_analysis.to_dict() if emotion_analysis else None,
            'user_preferences': {
                'language': user.preferred_language,
                'age_range': user.age_range,
                'cultural_context': 'Indian',
                'anonymous_mode': user.is_anonymous_mode
            },
            'session_context': {
                'session_type': context['session_type'],
                'message_count': context['conversation_length'],
                'previous_topics': context.get('emotional_patterns', [])
            }
        }
        
        # Generate response using the enhanced AI
        ai_response = self.wellness_ai.generate_response(
            user_message=content,
            context=personalized_context,
            conversation_history=context.get('previous_messages', [])
        )
        
        response_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            'content': ai_response,
            'response_time_ms': int(response_time)
        }
    
    def _save_message(self, session_id: str, role: MessageRole, content: str,
                     emotion_analysis: Optional[EmotionAnalysis] = None,
                     crisis_level: CrisisLevel = CrisisLevel.NONE,
                     safety_result: Optional[SafetyCheckResult] = None,
                     response_time_ms: Optional[int] = None) -> Message:
        """Save message to database"""
        # Get next sequence number
        last_message = Message.query.filter_by(
            chat_session_id=session_id
        ).order_by(Message.sequence_number.desc()).first()
        
        sequence_number = (last_message.sequence_number + 1) if last_message else 1
        
        message = Message(
            chat_session_id=session_id,
            role=role,
            content=content,
            sequence_number=sequence_number,
            response_time_ms=response_time_ms,
            emotion_analysis=json.dumps(emotion_analysis.to_dict()) if emotion_analysis else None,
            crisis_level=crisis_level,
            sentiment_score=emotion_analysis.sentiment_score if emotion_analysis else None,
            safety_check_passed=safety_result.is_safe if safety_result else True,
            flagged_content=json.dumps(safety_result.flags) if safety_result else None
        )
        
        db.session.add(message)
        
        # Update session message count and last message time
        session = ChatSession.query.get(session_id)
        session.message_count += 1
        session.last_message_at = datetime.now(timezone.utc)
        
        return message
    
    def _update_session_metadata(self, session: ChatSession, emotion_analysis: Optional[EmotionAnalysis], crisis_result):
        """Update session metadata with new analysis"""
        # Update crisis information
        if crisis_result and crisis_result.level != CrisisLevel.NONE:
            session.crisis_alerts_count += 1
            if not session.highest_crisis_level or crisis_result.level.value > session.highest_crisis_level.value:
                session.highest_crisis_level = crisis_result.level
        
        # Update dominant emotions
        if emotion_analysis:
            current_emotions = json.loads(session.dominant_emotions) if session.dominant_emotions else {}
            emotion_name = emotion_analysis.primary_emotion.value
            current_emotions[emotion_name] = current_emotions.get(emotion_name, 0) + 1
            session.dominant_emotions = json.dumps(current_emotions)
    
    def _generate_session_title(self, session: ChatSession) -> str:
        """Generate session title based on content"""
        # Get first few messages
        messages = Message.query.filter_by(
            chat_session_id=session.id,
            is_deleted=False
        ).order_by(Message.sequence_number.asc()).limit(3).all()
        
        if not messages:
            return f"Chat from {session.created_at.strftime('%B %d, %Y')}"
        
        # Simple title generation based on dominant emotions or topics
        user_messages = [msg.content for msg in messages if msg.role == MessageRole.USER]
        if user_messages:
            first_message = user_messages[0][:50]
            if len(first_message) < len(user_messages[0]):
                first_message += "..."
            return first_message
        
        return f"Chat from {session.created_at.strftime('%B %d, %Y')}"
    
    def _update_user_analytics(self, user: User, emotion_analysis: Optional[EmotionAnalysis], crisis_result):
        """Update user analytics"""
        today = datetime.now(timezone.utc).date()
        
        # Get or create today's analytics
        analytics = UserAnalytics.query.filter_by(
            user_id=user.id,
            date=today
        ).first()
        
        if not analytics:
            analytics = UserAnalytics(
                user_id=user.id,
                date=today,
                week_start=today - timedelta(days=today.weekday()),
                month_start=today.replace(day=1)
            )
            db.session.add(analytics)
        
        # Update metrics
        analytics.total_messages += 1
        
        if emotion_analysis:
            # Update emotional data
            emotions = json.loads(analytics.dominant_emotions) if analytics.dominant_emotions else {}
            emotion_name = emotion_analysis.primary_emotion.value
            emotions[emotion_name] = emotions.get(emotion_name, 0) + 1
            analytics.dominant_emotions = json.dumps(emotions)
            
            # Update sentiment
            if analytics.average_sentiment is None:
                analytics.average_sentiment = emotion_analysis.sentiment_score
            else:
                # Running average
                total_messages = analytics.total_messages
                analytics.average_sentiment = (
                    (analytics.average_sentiment * (total_messages - 1) + emotion_analysis.sentiment_score)
                    / total_messages
                )
        
        if crisis_result and crisis_result.level != CrisisLevel.NONE:
            analytics.crisis_alerts += 1
    
    def delete_chat_session(self, session_id: str, user_id: str) -> bool:
        """Soft delete chat session"""
        try:
            session = ChatSession.query.filter_by(
                id=session_id,
                user_id=user_id
            ).first()
            
            if not session:
                return False
            
            session.is_deleted = True
            # Also soft delete all messages
            Message.query.filter_by(chat_session_id=session_id).update({'is_deleted': True})
            
            db.session.commit()
            return True
        
        except Exception as e:
            logger.error(f"Error deleting chat session {session_id}: {e}")
            db.session.rollback()
            return False
    
    def search_chat_history(self, user_id: str, query: str, limit: int = 20) -> List[Dict]:
        """Search through user's chat history"""
        try:
            # Simple text search in messages
            messages = db.session.query(Message, ChatSession).join(
                ChatSession, Message.chat_session_id == ChatSession.id
            ).filter(
                ChatSession.user_id == user_id,
                ChatSession.is_deleted == False,
                Message.is_deleted == False,
                Message.content.contains(query)
            ).order_by(Message.created_at.desc()).limit(limit).all()
            
            results = []
            for message, session in messages:
                results.append({
                    'message': message.to_dict(),
                    'session': session.to_dict(include_messages=False),
                    'relevance_score': 1.0  # Simple relevance for now
                })
            
            return results
        
        except Exception as e:
            logger.error(f"Error searching chat history: {e}")
            return []