from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import find_user_by_email

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": "Invalid or missing token"}), 401
    return decorated

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            current_user_email = get_jwt_identity()
            user = find_user_by_email(current_user_email)
            
            if not user:
                return jsonify({"error": "User not found"}), 404
            
            user_roles = user.get("roles", [])
            
            if not any(role in user_roles for role in roles):
                return jsonify({"error": "Insufficient role permissions"}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator

def permission_required(required_permission):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            current_user_email = get_jwt_identity()
            user = find_user_by_email(current_user_email)
            
            if not user:
                return jsonify({"error": "User not found"}), 404
            
            user_permissions = user.get("permissions", [])
            
            if required_permission not in user_permissions:
                return jsonify({"error": "Insufficient permissions"}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator