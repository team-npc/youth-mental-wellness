"""
Database Models for Mental Wellness AI
User management, chat sessions, and message storage
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import uuid
import json
from enum import Enum

db = SQLAlchemy()

class UserStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class MessageRole(Enum):
    USER = "user"
    AI = "ai"
    SYSTEM = "system"

class CrisisLevel(Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class User(db.Model):
    """User model for authentication and profile management"""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    firebase_uid = db.Column(db.String(128), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(100), nullable=True)
    photo_url = db.Column(db.String(500), nullable=True)
    
    # Profile information
    age_range = db.Column(db.String(20), nullable=True)  # "13-17", "18-25", etc.
    preferred_language = db.Column(db.String(10), default="en")
    timezone = db.Column(db.String(50), default="Asia/Kolkata")
    
    # Privacy and settings
    is_anonymous_mode = db.Column(db.Boolean, default=False)
    crisis_contacts_enabled = db.Column(db.Boolean, default=True)
    data_retention_days = db.Column(db.Integer, default=90)
    
    # Account status
    status = db.Column(db.Enum(UserStatus), default=UserStatus.ACTIVE)
    email_verified = db.Column(db.Boolean, default=False)
    terms_accepted = db.Column(db.Boolean, default=False)
    privacy_policy_accepted = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    last_active = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    chat_sessions = db.relationship('ChatSession', backref='user', lazy=True, cascade='all, delete-orphan')
    user_analytics = db.relationship('UserAnalytics', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'display_name': self.display_name,
            'photo_url': self.photo_url,
            'age_range': self.age_range,
            'preferred_language': self.preferred_language,
            'timezone': self.timezone,
            'is_anonymous_mode': self.is_anonymous_mode,
            'crisis_contacts_enabled': self.crisis_contacts_enabled,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'last_active': self.last_active.isoformat()
        }

class ChatSession(db.Model):
    """Chat session model to group related conversations"""
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Session metadata
    title = db.Column(db.String(200), nullable=True)  # Auto-generated or user-set
    session_type = db.Column(db.String(50), default="general")  # general, crisis, therapy, etc.
    
    # Session analytics
    message_count = db.Column(db.Integer, default=0)
    crisis_alerts_count = db.Column(db.Integer, default=0)
    highest_crisis_level = db.Column(db.Enum(CrisisLevel), default=CrisisLevel.NONE)
    dominant_emotions = db.Column(db.Text, nullable=True)  # JSON array of emotions
    
    # Privacy and retention
    is_archived = db.Column(db.Boolean, default=False)
    is_deleted = db.Column(db.Boolean, default=False)
    auto_delete_at = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    last_message_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    messages = db.relationship('Message', backref='chat_session', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_messages=False):
        data = {
            'id': self.id,
            'title': self.title or f"Chat from {self.created_at.strftime('%B %d, %Y')}",
            'session_type': self.session_type,
            'message_count': self.message_count,
            'crisis_alerts_count': self.crisis_alerts_count,
            'highest_crisis_level': self.highest_crisis_level.value if self.highest_crisis_level else 'none',
            'dominant_emotions': json.loads(self.dominant_emotions) if self.dominant_emotions else [],
            'is_archived': self.is_archived,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'last_message_at': self.last_message_at.isoformat()
        }
        
        if include_messages and self.messages:
            data['messages'] = [msg.to_dict() for msg in self.messages if not msg.is_deleted]
            
        return data

class Message(db.Model):
    """Individual message model within chat sessions"""
    __tablename__ = 'messages'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    chat_session_id = db.Column(db.String(36), db.ForeignKey('chat_sessions.id'), nullable=False, index=True)
    
    # Message content
    role = db.Column(db.Enum(MessageRole), nullable=False)
    content = db.Column(db.Text, nullable=False)
    original_language = db.Column(db.String(10), nullable=True)
    translated_content = db.Column(db.Text, nullable=True)
    
    # Message metadata
    sequence_number = db.Column(db.Integer, nullable=False)  # Order within session
    response_time_ms = db.Column(db.Integer, nullable=True)  # AI response time
    
    # Analysis results
    emotion_analysis = db.Column(db.Text, nullable=True)  # JSON with emotion data
    crisis_level = db.Column(db.Enum(CrisisLevel), default=CrisisLevel.NONE)
    crisis_keywords = db.Column(db.Text, nullable=True)  # JSON array of detected keywords
    sentiment_score = db.Column(db.Float, nullable=True)  # -1 to 1
    
    # Content safety
    safety_check_passed = db.Column(db.Boolean, default=True)
    flagged_content = db.Column(db.Text, nullable=True)  # JSON with safety flags
    
    # Privacy and retention
    is_deleted = db.Column(db.Boolean, default=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'role': self.role.value,
            'content': self.content,
            'original_language': self.original_language,
            'translated_content': self.translated_content,
            'sequence_number': self.sequence_number,
            'response_time_ms': self.response_time_ms,
            'emotion_analysis': json.loads(self.emotion_analysis) if self.emotion_analysis else None,
            'crisis_level': self.crisis_level.value if self.crisis_level else 'none',
            'sentiment_score': self.sentiment_score,
            'safety_check_passed': self.safety_check_passed,
            'created_at': self.created_at.isoformat()
        }

class UserAnalytics(db.Model):
    """User analytics and insights for mental health tracking"""
    __tablename__ = 'user_analytics'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Analytics period
    date = db.Column(db.Date, nullable=False, index=True)
    week_start = db.Column(db.Date, nullable=False, index=True)
    month_start = db.Column(db.Date, nullable=False, index=True)
    
    # Conversation metrics
    total_messages = db.Column(db.Integer, default=0)
    total_sessions = db.Column(db.Integer, default=0)
    avg_session_length = db.Column(db.Float, default=0.0)
    
    # Emotional insights
    dominant_emotions = db.Column(db.Text, nullable=True)  # JSON with emotion frequencies
    average_sentiment = db.Column(db.Float, nullable=True)
    mood_trend = db.Column(db.String(50), nullable=True)  # improving, stable, declining
    
    # Crisis and safety metrics
    crisis_alerts = db.Column(db.Integer, default=0)
    safety_interventions = db.Column(db.Integer, default=0)
    resources_accessed = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'date': self.date.isoformat(),
            'total_messages': self.total_messages,
            'total_sessions': self.total_sessions,
            'avg_session_length': self.avg_session_length,
            'dominant_emotions': json.loads(self.dominant_emotions) if self.dominant_emotions else {},
            'average_sentiment': self.average_sentiment,
            'mood_trend': self.mood_trend,
            'crisis_alerts': self.crisis_alerts,
            'safety_interventions': self.safety_interventions,
            'resources_accessed': self.resources_accessed
        }

class SystemLog(db.Model):
    """System logs for monitoring and debugging"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Log metadata
    level = db.Column(db.String(20), nullable=False, index=True)  # INFO, WARNING, ERROR, CRITICAL
    category = db.Column(db.String(50), nullable=False, index=True)  # auth, chat, crisis, etc.
    message = db.Column(db.Text, nullable=False)
    
    # Context
    user_id = db.Column(db.String(36), nullable=True, index=True)
    session_id = db.Column(db.String(36), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.Text, nullable=True)
    
    # Additional data
    extra_data = db.Column(db.Text, nullable=True)  # JSON with additional context
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

def init_db(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create indexes for better performance
        try:
            with db.engine.connect() as conn:
                conn.execute(db.text('CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC)'))
                conn.execute(db.text('CREATE INDEX IF NOT EXISTS idx_chat_sessions_last_message ON chat_sessions(last_message_at DESC)'))
                conn.execute(db.text('CREATE INDEX IF NOT EXISTS idx_users_last_active ON users(last_active DESC)'))
                conn.commit()
        except Exception as e:
            print(f"Index creation warning: {e}")