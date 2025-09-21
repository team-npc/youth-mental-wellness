"""
Enhanced API endpoints for authentication and personalized chat
"""

from flask import request, jsonify
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)

def add_enhanced_routes(app, db, User, firebase_auth, require_auth, get_current_user_id, personalized_chat):
    """Add enhanced routes to Flask app"""
    
    # ================================
    # AUTHENTICATION ENDPOINTS
    # ================================

    @app.route('/api/auth/register', methods=['POST'])
    def register_user():
        """Register new user with Firebase token"""
        try:
            data = request.get_json()
            firebase_token = data.get('firebase_token')
            
            if not firebase_token:
                return jsonify({'error': 'Firebase token required'}), 400
            
            # Verify Firebase token
            decoded_token = firebase_auth.verify_firebase_token(firebase_token)
            if not decoded_token:
                return jsonify({'error': 'Invalid Firebase token'}), 401
            
            # Check if user already exists
            existing_user = User.query.filter_by(firebase_uid=decoded_token['uid']).first()
            if existing_user:
                return jsonify({'error': 'User already exists', 'user': existing_user.to_dict()}), 409
            
            # Create new user
            user = User(
                firebase_uid=decoded_token['uid'],
                email=decoded_token.get('email'),
                display_name=data.get('display_name', decoded_token.get('name')),
                photo_url=decoded_token.get('picture'),
                age_range=data.get('age_range'),
                preferred_language=data.get('preferred_language', 'en'),
                email_verified=decoded_token.get('email_verified', False),
                terms_accepted=data.get('terms_accepted', False),
                privacy_policy_accepted=data.get('privacy_policy_accepted', False)
            )
            
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"New user registered: {user.id}")
            return jsonify({'user': user.to_dict(), 'status': 'success'}), 201
            
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            db.session.rollback()
            return jsonify({'error': 'Registration failed'}), 500

    @app.route('/api/auth/login', methods=['POST'])
    def login_user():
        """Login user with Firebase token"""
        try:
            data = request.get_json()
            firebase_token = data.get('firebase_token')
            
            if not firebase_token:
                return jsonify({'error': 'Firebase token required'}), 400
            
            # Verify Firebase token
            decoded_token = firebase_auth.verify_firebase_token(firebase_token)
            if not decoded_token:
                return jsonify({'error': 'Invalid Firebase token'}), 401
            
            # Get user from database
            user = User.query.filter_by(firebase_uid=decoded_token['uid']).first()
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Update last active
            user.last_active = datetime.now(timezone.utc)
            db.session.commit()
            
            logger.info(f"User logged in: {user.id}")
            return jsonify({'user': user.to_dict(), 'status': 'success'}), 200
            
        except Exception as e:
            logger.error(f"Error logging in user: {e}")
            return jsonify({'error': 'Login failed'}), 500

    @app.route('/api/auth/profile', methods=['GET'])
    @require_auth
    def get_user_profile():
        """Get current user profile"""
        try:
            user_id = get_current_user_id()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            return jsonify({'user': user.to_dict()}), 200
            
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return jsonify({'error': 'Failed to get profile'}), 500

    @app.route('/api/auth/profile', methods=['PUT'])
    @require_auth
    def update_user_profile():
        """Update user profile"""
        try:
            user_id = get_current_user_id()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            data = request.get_json()
            
            # Update allowed fields
            if 'display_name' in data:
                user.display_name = data['display_name']
            if 'age_range' in data:
                user.age_range = data['age_range']
            if 'preferred_language' in data:
                user.preferred_language = data['preferred_language']
            if 'timezone' in data:
                user.timezone = data['timezone']
            if 'is_anonymous_mode' in data:
                user.is_anonymous_mode = data['is_anonymous_mode']
            if 'crisis_contacts_enabled' in data:
                user.crisis_contacts_enabled = data['crisis_contacts_enabled']
            
            user.updated_at = datetime.now(timezone.utc)
            db.session.commit()
            
            return jsonify({'user': user.to_dict(), 'status': 'success'}), 200
            
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            db.session.rollback()
            return jsonify({'error': 'Failed to update profile'}), 500

    # ================================
    # ENHANCED CHAT ENDPOINTS
    # ================================

    @app.route('/api/chat/sessions', methods=['GET'])
    @require_auth
    def get_chat_sessions():
        """Get user's chat history"""
        try:
            user_id = get_current_user_id()
            limit = min(int(request.args.get('limit', 50)), 100)
            offset = max(int(request.args.get('offset', 0)), 0)
            
            sessions = personalized_chat.get_chat_history(user_id, limit, offset)
            
            return jsonify({
                'sessions': [session.to_dict() for session in sessions],
                'total': len(sessions),
                'limit': limit,
                'offset': offset
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting chat sessions: {e}")
            return jsonify({'error': 'Failed to get chat sessions'}), 500

    @app.route('/api/chat/sessions', methods=['POST'])
    @require_auth
    def create_chat_session():
        """Create new chat session"""
        try:
            user_id = get_current_user_id()
            data = request.get_json()
            
            session_type = data.get('session_type', 'general')
            session = personalized_chat.create_chat_session(user_id, session_type)
            
            if not session:
                return jsonify({'error': 'Failed to create chat session'}), 500
            
            return jsonify({'session': session.to_dict(), 'status': 'success'}), 201
            
        except Exception as e:
            logger.error(f"Error creating chat session: {e}")
            return jsonify({'error': 'Failed to create chat session'}), 500

    @app.route('/api/chat/sessions/<session_id>', methods=['GET'])
    @require_auth
    def get_chat_session(session_id):
        """Get specific chat session with messages"""
        try:
            user_id = get_current_user_id()
            session = personalized_chat.get_chat_session(session_id, user_id, include_messages=True)
            
            if not session:
                return jsonify({'error': 'Chat session not found'}), 404
            
            return jsonify({'session': session.to_dict(include_messages=True)}), 200
            
        except Exception as e:
            logger.error(f"Error getting chat session: {e}")
            return jsonify({'error': 'Failed to get chat session'}), 500

    @app.route('/api/chat/sessions/<session_id>/messages', methods=['POST'])
    @require_auth
    def send_message(session_id):
        """Send message to chat session"""
        try:
            user_id = get_current_user_id()
            data = request.get_json()
            
            content = data.get('content')
            if not content or not content.strip():
                return jsonify({'error': 'Message content required'}), 400
            
            response = personalized_chat.process_message(user_id, session_id, content.strip())
            
            if response.get('status') == 'error':
                return jsonify(response), 400
            elif response.get('status') == 'blocked':
                return jsonify(response), 403
            elif response.get('status') == 'rate_limited':
                return jsonify(response), 429
            
            return jsonify(response), 200
            
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return jsonify({'error': 'Failed to send message'}), 500

    @app.route('/api/chat/sessions/<session_id>', methods=['DELETE'])
    @require_auth
    def delete_chat_session(session_id):
        """Delete chat session"""
        try:
            user_id = get_current_user_id()
            success = personalized_chat.delete_chat_session(session_id, user_id)
            
            if not success:
                return jsonify({'error': 'Failed to delete chat session'}), 500
            
            return jsonify({'status': 'success', 'message': 'Chat session deleted'}), 200
            
        except Exception as e:
            logger.error(f"Error deleting chat session: {e}")
            return jsonify({'error': 'Failed to delete chat session'}), 500

    @app.route('/api/chat/search', methods=['GET'])
    @require_auth
    def search_chat_history():
        """Search through chat history"""
        try:
            user_id = get_current_user_id()
            query = request.args.get('q', '').strip()
            limit = min(int(request.args.get('limit', 20)), 100)
            
            if not query:
                return jsonify({'error': 'Search query required'}), 400
            
            results = personalized_chat.search_chat_history(user_id, query, limit)
            
            return jsonify({
                'results': results,
                'query': query,
                'total': len(results)
            }), 200
            
        except Exception as e:
            logger.error(f"Error searching chat history: {e}")
            return jsonify({'error': 'Failed to search chat history'}), 500