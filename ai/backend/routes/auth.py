"""
Authentication routes for user login, logout, and session management.
"""

from flask import Blueprint, request, jsonify, session, redirect, url_for
from database.db import db
from database.models import User
from utils.validators import Validators
from utils.logger import logger
import bcrypt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and create session.
    
    Request body:
    {
        "username": "admin",
        "password": "admin123"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        # Validate inputs
        valid_user, user_msg = Validators.validate_username(username)
        if not valid_user:
            return jsonify({'success': False, 'message': user_msg}), 400
        
        valid_pass, pass_msg = Validators.validate_password(password)
        if not valid_pass:
            return jsonify({'success': False, 'message': pass_msg}), 400
        
        # Find user in database
        user = User.query.filter_by(username=username).first()
        
        if not user:
            logger.warning(f"Failed login attempt for username: {username}")
            return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
        
        # Verify password
        if bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
            # Create session
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session.permanent = True
            
            logger.info(f"User logged in successfully: {username}")
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'role': user.role
                }
            }), 200
        else:
            logger.warning(f"Failed login attempt for username: {username}")
            return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
            
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user and clear session."""
    try:
        username = session.get('username', 'unknown')
        session.clear()
        logger.info(f"User logged out: {username}")
        return jsonify({'success': True, 'message': 'Logged out successfully'}), 200
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@auth_bp.route('/session', methods=['GET'])
def get_session():
    """Get current session information."""
    if 'user_id' in session:
        return jsonify({
            'success': True,
            'authenticated': True,
            'user': {
                'id': session['user_id'],
                'username': session['username'],
                'role': session.get('role', 'user')
            }
        }), 200
    else:
        return jsonify({
            'success': True,
            'authenticated': False
        }), 200

def login_required(f):
    """
    Decorator to require authentication for routes.
    
    Usage:
        @app.route('/protected')
        @login_required
        def protected_route():
            return "Protected content"
    """
    from functools import wraps
    from flask import jsonify
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Authentication required'
            }), 401
        return f(*args, **kwargs)
    return decorated_function
