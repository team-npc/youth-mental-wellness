"""
Mental Wellness AI - Enhanced Flask Application
Personalized, authenticated mental health support for Indian youth
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import os
import uuid
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv
import secrets

# Import our enhanced modules
from src.mental_wellness_ai import MentalWellnessAI
from src.emotion_analysis import IndianYouthEmotionDetector
from src.resource_recommendations import ResourceRecommendationEngine
from src.crisis_detection import CrisisDetectionEngine
from src.database_models import db, init_db, User, ChatSession, Message
from src.auth_service import firebase_auth, require_auth, get_current_user_id, auth_manager
from src.personalized_chat_service import PersonalizedChatService
from src.enhanced_routes import add_enhanced_routes

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mental_wellness.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', secrets.token_hex(32))

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///mental_wellness.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['USE_FIREBASE_AUTH'] = os.getenv('USE_FIREBASE_AUTH', 'True').lower() == 'true'

# Configure CORS for security
CORS(app, origins=['http://localhost:5000', 'http://127.0.0.1:5000'], supports_credentials=True)

# Initialize database
init_db(app)

# Initialize authentication
auth_manager.init_app(app)

# Initialize AI components
try:
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    
    # Initialize legacy components for backward compatibility
    wellness_ai = MentalWellnessAI(gemini_api_key)
    emotion_detector = IndianYouthEmotionDetector()
    resource_engine = ResourceRecommendationEngine()
    crisis_detector = CrisisDetectionEngine()
    
    # Initialize enhanced personalized chat service
    personalized_chat = PersonalizedChatService(gemini_api_key)
    
    # Add enhanced routes
    add_enhanced_routes(app, db, User, firebase_auth, require_auth, get_current_user_id, personalized_chat)
    
    logger.info("Mental Wellness AI components initialized successfully")
    
except Exception as e:
    logger.error(f"Failed to initialize AI components: {e}")
    wellness_ai = None
    emotion_detector = None
    resource_engine = None
    crisis_detector = None

# Session configuration
app.config['SESSION_TIMEOUT'] = int(os.getenv('SESSION_TIMEOUT', 3600))  # 1 hour
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(seconds=app.config['SESSION_TIMEOUT'])

@app.before_request
def before_request():
    """Security and session management"""
    # Generate anonymous session ID if none exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['created_at'] = datetime.now().isoformat()
        session.permanent = True
    
    # Check session timeout
    if 'created_at' in session:
        created_at = datetime.fromisoformat(session['created_at'])
        if datetime.now() - created_at > timedelta(seconds=app.config['SESSION_TIMEOUT']):
            session.clear()
            return jsonify({'error': 'Session expired for your privacy'}), 401

@app.route('/')
def index():
    """Main chat interface"""
    return render_template('index.html')

@app.route('/privacy')
def privacy():
    """Privacy policy page"""
    return render_template('privacy.html')

@app.route('/resources')
def resources():
    """Mental health resources page"""
    return render_template('resources.html')

@app.route('/signin')
def signin():
    """Dedicated sign-in page"""
    return render_template('signin.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    if not wellness_ai:
        return jsonify({
            'error': 'AI service unavailable. Please try again later.',
            'emergency_contacts': [
                {'name': 'Vandrevala Foundation', 'number': '1860-2662-345'},
                {'name': 'AASRA', 'number': '022-27546669'}
            ]
        }), 503
    
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        is_authenticated = data.get('is_authenticated', False)
        trial_queries_remaining = data.get('trial_queries_remaining', 0)
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        if len(user_message) > 2000:  # Reasonable message length limit
            return jsonify({'error': 'Message too long. Please keep it under 2000 characters.'}), 400
        
        # Check trial limitations for non-authenticated users
        if not is_authenticated and trial_queries_remaining <= 0:
            return jsonify({
                'response': 'You\'ve reached the limit for trial access. Please sign in to continue unlimited conversations with MindMitra. Your mental health matters, and I\'m here to help once you create an account.',
                'is_trial_limit': True,
                'requires_authentication': True
            })
        
        session_id = session['session_id']
        
        # Perform emotion analysis
        emotion_analysis = emotion_detector.analyze_emotion(user_message)
        
        # Crisis detection
        crisis_assessment = crisis_detector.assess_crisis_level(
            user_message, 
            emotion_analysis
        )
        
        # Handle crisis situations immediately
        if crisis_assessment.crisis_level.value in ['high_risk', 'imminent_danger']:
            crisis_response = crisis_detector.format_crisis_response(crisis_assessment)
            
            return jsonify({
                'response': crisis_response,
                'is_crisis': True,
                'crisis_level': crisis_assessment.crisis_level.value,
                'emergency_contacts': crisis_assessment.emergency_contacts,
                'requires_immediate_help': True,
                'session_id': session_id
            })
        
        # Generate AI response
        ai_response_data = wellness_ai.generate_response(session_id, user_message)
        
        # Get resource recommendations if appropriate
        recommendations = []
        if emotion_analysis.intensity.value >= 2:  # Moderate or higher intensity
            resource_recommendations = resource_engine.recommend_resources(
                emotion_analysis,
                emotion_analysis.cultural_context_markers,
                max_recommendations=3
            )
            recommendations = [
                {
                    'title': resource.title,
                    'description': resource.description,
                    'type': resource.resource_type.value,
                    'accessibility': resource.accessibility,
                    'estimated_time': resource.estimated_time,
                    'url': resource.url,
                    'contact_info': resource.contact_info
                }
                for resource, score in resource_recommendations
            ]
        
        # Get coping strategies if relevant
        coping_strategies = []
        if emotion_analysis.cultural_context_markers:
            coping_strategies = resource_engine.get_coping_strategies(
                emotion_analysis.cultural_context_markers,
                emotion_analysis.primary_emotion
            )
        
        response_data = {
            'response': ai_response_data['response'],
            'is_crisis': ai_response_data.get('is_crisis', False),
            'mood_level': emotion_analysis.primary_emotion.value,
            'intensity': emotion_analysis.intensity.value,
            'confidence': emotion_analysis.confidence,
            'cultural_context': emotion_analysis.cultural_context_markers,
            'recommendations': recommendations,
            'coping_strategies': coping_strategies[:2],  # Limit to 2 strategies
            'requires_followup': ai_response_data.get('requires_followup', False),
            'session_id': session_id,
            'trial_queries_remaining': trial_queries_remaining - 1 if not is_authenticated else None
        }
        
        # Add mild crisis resources if needed
        if crisis_assessment.crisis_level.value in ['moderate_risk', 'mild_concern']:
            response_data['support_contacts'] = crisis_assessment.emergency_contacts
        
        logger.info(f"Chat response generated for session {session_id[:8]}...")
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({
            'error': 'I apologize, but I\'m having technical difficulties. Your wellbeing is important - please reach out to a crisis helpline if you need immediate help.',
            'emergency_contacts': [
                {'name': 'Vandrevala Foundation 24/7', 'number': '1860-2662-345'},
                {'name': 'National Emergency', 'number': '102'}
            ]
        }), 500

@app.route('/api/resources', methods=['GET'])
def get_resources():
    """Get mental health resources"""
    try:
        resource_type = request.args.get('type', 'all')
        city = request.args.get('city', '')
        
        if resource_type == 'emergency':
            emergency_resources = resource_engine.get_emergency_resources()
            return jsonify({'resources': emergency_resources})
        
        elif resource_type == 'professional':
            professional_help = resource_engine.get_professional_help(city)
            return jsonify({'resources': professional_help})
        
        else:
            # Return general resources
            all_resources = []
            for resource in resource_engine.resource_db.resources:
                all_resources.append({
                    'title': resource.title,
                    'description': resource.description,
                    'type': resource.resource_type.value,
                    'accessibility': resource.accessibility,
                    'format': resource.format,
                    'estimated_time': resource.estimated_time,
                    'url': resource.url,
                    'contact_info': resource.contact_info,
                    'cultural_relevance': resource.cultural_relevance
                })
            
            return jsonify({'resources': all_resources})
    
    except Exception as e:
        logger.error(f"Error in resources endpoint: {e}")
        return jsonify({'error': 'Unable to load resources'}), 500

@app.route('/api/coping-strategies', methods=['GET'])
def get_coping_strategies():
    """Get coping strategies for specific situations"""
    try:
        situation = request.args.get('situation', 'general')
        
        strategies = []
        if situation in resource_engine.resource_db.coping_strategies:
            strategies = resource_engine.resource_db.coping_strategies[situation]
        else:
            # Return general strategies
            for strategy_list in resource_engine.resource_db.coping_strategies.values():
                strategies.extend(strategy_list[:2])  # 2 from each category
        
        return jsonify({'strategies': strategies[:6]})  # Limit to 6 total
    
    except Exception as e:
        logger.error(f"Error in coping strategies endpoint: {e}")
        return jsonify({'error': 'Unable to load coping strategies'}), 500

@app.route('/api/session/cleanup', methods=['POST'])
def cleanup_session():
    """Clean up session for privacy"""
    try:
        if wellness_ai:
            wellness_ai.cleanup_old_sessions(hours=1)  # Clean sessions older than 1 hour
        
        # Clear current session
        session.clear()
        
        return jsonify({'status': 'Session cleaned up successfully'})
    
    except Exception as e:
        logger.error(f"Error in session cleanup: {e}")
        return jsonify({'error': 'Cleanup failed'}), 500

@app.route('/api/firebase-config', methods=['GET'])
def get_firebase_config():
    """Serve Firebase configuration for frontend"""
    firebase_config = {
        'apiKey': os.getenv('FIREBASE_API_KEY'),
        'authDomain': os.getenv('FIREBASE_AUTH_DOMAIN'),
        'projectId': os.getenv('FIREBASE_PROJECT_ID'),
        'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET'),
        'messagingSenderId': os.getenv('FIREBASE_MESSAGING_SENDER_ID'),
        'appId': os.getenv('FIREBASE_APP_ID'),
        'measurementId': os.getenv('FIREBASE_MEASUREMENT_ID')
    }
    
    # Remove any None values
    firebase_config = {k: v for k, v in firebase_config.items() if v is not None}
    
    return jsonify(firebase_config)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    status = {
        'status': 'healthy' if wellness_ai else 'degraded',
        'components': {
            'ai_engine': wellness_ai is not None,
            'emotion_detector': emotion_detector is not None,
            'resource_engine': resource_engine is not None,
            'crisis_detector': crisis_detector is not None
        },
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify(status)

@app.route('/favicon.ico')
def favicon():
    """Handle favicon requests"""
    from flask import Response
    # Return an empty response for favicon requests
    return Response('', status=204, mimetype='image/x-icon')

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return render_template('500.html'), 500

# Security headers
@app.after_request
def after_request(response):
    """Add security headers"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' fonts.googleapis.com; font-src 'self' fonts.gstatic.com"
    
    return response

if __name__ == '__main__':
    # Development server configuration
    debug_mode = os.getenv('DEBUG', 'True').lower() in ['true', '1', 'yes']
    port = int(os.getenv('PORT', 5000))
    
    logger.info(f"Starting Mental Wellness AI server on port {port}")
    logger.info(f"Debug mode: {debug_mode}")
    
    if not os.getenv('GEMINI_API_KEY'):
        logger.warning("GEMINI_API_KEY not set. Please configure your API key in .env file")
    
    app.run(
        host='localhost',
        port=port,
        debug=debug_mode,
        threaded=True
    )