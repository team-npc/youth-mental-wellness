"""
Firebase Authentication Service
Handles user authentication, registration, and session management
"""

import firebase_admin
from firebase_admin import credentials, auth
import os
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime, timezone
import jwt
from functools import wraps
from flask import request, jsonify, current_app

logger = logging.getLogger(__name__)

class FirebaseAuthService:
    def __init__(self, service_account_path: Optional[str] = None):
        """Initialize Firebase Admin SDK"""
        try:
            if service_account_path and os.path.exists(service_account_path):
                # Use service account file
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)
            else:
                # Use default credentials or environment variables
                firebase_admin.initialize_app()
            
            logger.info("Firebase Admin SDK initialized successfully")
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}")
            self.initialized = False
    
    def verify_firebase_token(self, id_token: str) -> Optional[Dict]:
        """Verify Firebase ID token and return decoded token"""
        if not self.initialized:
            logger.error("Firebase not initialized")
            return None
        
        try:
            decoded_token = auth.verify_id_token(id_token)
            return decoded_token
        except auth.ExpiredIdTokenError:
            logger.error("Firebase token expired")
            return None
        except auth.InvalidIdTokenError:
            logger.error("Invalid Firebase token")
            return None
        except Exception as e:
            logger.error(f"Token verification error: {e}")
            return None
    
    def get_user_by_uid(self, uid: str) -> Optional[Dict]:
        """Get Firebase user by UID"""
        if not self.initialized:
            return None
        
        try:
            user_record = auth.get_user(uid)
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'photo_url': user_record.photo_url,
                'email_verified': user_record.email_verified,
                'disabled': user_record.disabled,
                'provider_data': [
                    {
                        'uid': provider.uid,
                        'email': provider.email,
                        'provider_id': provider.provider_id,
                        'display_name': provider.display_name,
                        'photo_url': provider.photo_url
                    }
                    for provider in user_record.provider_data
                ]
            }
        except auth.UserNotFoundError:
            logger.error(f"User not found: {uid}")
            return None
        except Exception as e:
            logger.error(f"Error getting user {uid}: {e}")
            return None
    
    def create_custom_token(self, uid: str, additional_claims: Optional[Dict] = None) -> Optional[str]:
        """Create custom token for user"""
        if not self.initialized:
            return None
        
        try:
            custom_token = auth.create_custom_token(uid, additional_claims)
            return custom_token.decode('utf-8')
        except Exception as e:
            logger.error(f"Error creating custom token: {e}")
            return None
    
    def update_user(self, uid: str, **kwargs) -> bool:
        """Update Firebase user"""
        if not self.initialized:
            return False
        
        try:
            auth.update_user(uid, **kwargs)
            return True
        except Exception as e:
            logger.error(f"Error updating user {uid}: {e}")
            return False
    
    def delete_user(self, uid: str) -> bool:
        """Delete Firebase user"""
        if not self.initialized:
            return False
        
        try:
            auth.delete_user(uid)
            return True
        except Exception as e:
            logger.error(f"Error deleting user {uid}: {e}")
            return False

# Global instance
firebase_auth = FirebaseAuthService()

def require_auth(f):
    """Decorator to require authentication for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401
        
        id_token = auth_header.split('Bearer ')[1]
        
        # Verify Firebase token
        decoded_token = firebase_auth.verify_firebase_token(id_token)
        if not decoded_token:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user info to request context
        request.current_user = decoded_token
        request.user_id = decoded_token.get('uid')
        request.user_email = decoded_token.get('email')
        
        return f(*args, **kwargs)
    
    return decorated_function

def get_current_user() -> Optional[Dict]:
    """Get current authenticated user from request context"""
    return getattr(request, 'current_user', None)

def get_current_user_id() -> Optional[str]:
    """Get current authenticated user ID from request context"""
    return getattr(request, 'user_id', None)

class JWTAuthService:
    """Fallback JWT authentication service for development"""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    def create_token(self, user_data: Dict) -> str:
        """Create JWT token"""
        payload = {
            'user_id': user_data.get('id'),
            'email': user_data.get('email'),
            'exp': datetime.utcnow().timestamp() + (24 * 60 * 60),  # 24 hours
            'iat': datetime.utcnow().timestamp(),
            'iss': 'mindmitra-app'
        }
        
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            logger.error("JWT token expired")
            return None
        except jwt.InvalidTokenError:
            logger.error("Invalid JWT token")
            return None
        except Exception as e:
            logger.error(f"JWT verification error: {e}")
            return None

def require_jwt_auth(f):
    """Decorator for JWT authentication (development fallback)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401
        
        token = auth_header.split('Bearer ')[1]
        jwt_service = JWTAuthService(current_app.config['SECRET_KEY'])
        
        decoded_token = jwt_service.verify_token(token)
        if not decoded_token:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        request.current_user = decoded_token
        request.user_id = decoded_token.get('user_id')
        request.user_email = decoded_token.get('email')
        
        return f(*args, **kwargs)
    
    return decorated_function

class AuthenticationManager:
    """Unified authentication manager"""
    
    def __init__(self, app=None):
        self.firebase_auth = firebase_auth
        self.jwt_service = None
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize with Flask app"""
        self.jwt_service = JWTAuthService(app.config['SECRET_KEY'])
        
        # Choose authentication method based on configuration
        self.use_firebase = app.config.get('USE_FIREBASE_AUTH', True)
        
        if self.use_firebase and not self.firebase_auth.initialized:
            logger.warning("Firebase not available, falling back to JWT")
            self.use_firebase = False
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """Verify authentication token"""
        if self.use_firebase:
            return self.firebase_auth.verify_firebase_token(token)
        else:
            return self.jwt_service.verify_token(token)
    
    def create_token(self, user_data: Dict) -> Optional[str]:
        """Create authentication token"""
        if self.use_firebase:
            return self.firebase_auth.create_custom_token(user_data.get('firebase_uid'))
        else:
            return self.jwt_service.create_token(user_data)

# Global authentication manager
auth_manager = AuthenticationManager()