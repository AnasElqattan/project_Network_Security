from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity
from flask_cors import CORS
from config import Config
from models import init_db, find_user_by_email, find_user_by_username
from utils import hash_password, verify_password, validate_email, validate_password_strength
from middleware import token_required, role_required, permission_required
from bson import ObjectId

app = Flask(__name__)
CORS(app)

app.config.from_object(Config)

jwt = JWTManager(app)
init_db(app)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({"error": "Missing fields"}), 400
    
    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    is_valid, message = validate_password_strength(password)
    if not is_valid:
        return jsonify({"error": message}), 400
    
    if find_user_by_email(email):
        return jsonify({"error": "Email already exists"}), 400
    
    if find_user_by_username(username):
        return jsonify({"error": "Username already exists"}), 400
    
    password_hash, salt = hash_password(password)
    
    from models import create_user
    create_user(username, email, password_hash, salt)
    
    return jsonify({"message": "User registered successfully"}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400
    
    user = find_user_by_email(email)
    
    if not user or not verify_password(password, user['password_hash']):
        return jsonify({"error": "Invalid credentials"}), 401
    
    if not user.get('is_active', True):
        return jsonify({"error": "Account is disabled"}), 403
    
    access_token = create_access_token(identity=email)
    
    return jsonify({
        "access_token": access_token,
        "user": {
            "username": user['username'],
            "email": user['email'],
            "roles": user.get('roles', []),
            "permissions": user.get('permissions', [])
        }
    }), 200

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile():
    current_user_email = get_jwt_identity()
    user = find_user_by_email(current_user_email)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "username": user['username'],
        "email": user['email'],
        "roles": user.get('roles', []),
        "permissions": user.get('permissions', [])
    }), 200

@app.route('/api/admin/users', methods=['GET'])
@token_required
@role_required(['admin'])
def get_all_users():
    from models import mongo
    users = list(mongo.db.users.find({}, {"password_hash": 0, "salt": 0}))
    
    for user in users:
        user['_id'] = str(user['_id'])
    
    return jsonify(users), 200

@app.route('/api/admin/user/<user_id>/permissions', methods=['PUT'])
@token_required
@permission_required('manage_permissions')
def update_user_permissions(user_id):
    data = request.json
    permissions = data.get('permissions', [])
    
    from models import update_user_permissions
    result = update_user_permissions(ObjectId(user_id), permissions)
    
    if result.modified_count == 0:
        return jsonify({"error": "User not found or no changes made"}), 404
    
    return jsonify({"message": "Permissions updated successfully"}), 200

@app.route('/api/admin/user/<user_id>/roles', methods=['PUT'])
@token_required
@role_required(['admin'])
def update_user_roles(user_id):
    data = request.json
    roles = data.get('roles', [])
    
    from models import update_user_roles
    result = update_user_roles(ObjectId(user_id), roles)
    
    if result.modified_count == 0:
        return jsonify({"error": "User not found or no changes made"}), 404
    
    return jsonify({"message": "Roles updated successfully"}), 200

@app.route('/api/admin/assign-permission-to-user', methods=['POST'])
@token_required
@role_required(['admin'])
def assign_permission_to_user():
    data = request.json
    user_email = data.get('email')
    permission = data.get('permission')
    
    user = find_user_by_email(user_email)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    current_permissions = user.get('permissions', [])
    if permission not in current_permissions:
        current_permissions.append(permission)
        from models import mongo
        mongo.db.users.update_one(
            {"_id": user['_id']},
            {"$set": {"permissions": current_permissions}}
        )
    
    return jsonify({"message": f"Permission {permission} assigned to {user_email}"}), 200

@app.route('/api/public/data', methods=['GET'])
def public_data():
    return jsonify({"data": "This is public data anyone can see"}), 200

@app.route('/api/user/data', methods=['GET'])
@token_required
def user_data():
    return jsonify({"data": "This is protected user data"}), 200

@app.route('/api/admin/data', methods=['GET'])
@token_required
@role_required(['admin'])
def admin_data():
    return jsonify({"data": "This is admin only data"}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)