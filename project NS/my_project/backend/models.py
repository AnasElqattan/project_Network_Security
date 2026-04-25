from flask_pymongo import PyMongo

mongo = PyMongo()

def init_db(app):
    mongo.init_app(app)

def create_user(username, email, password_hash, salt, roles=None, permissions=None):
    if roles is None:
        roles = ["user"]
    if permissions is None:
        permissions = []
    
    return mongo.db.users.insert_one({
        "username": username,
        "email": email,
        "password_hash": password_hash,
        "salt": salt,
        "roles": roles,
        "permissions": permissions,
        "is_active": True
    })

def find_user_by_email(email):
    return mongo.db.users.find_one({"email": email})

def find_user_by_username(username):
    return mongo.db.users.find_one({"username": username})

def update_user_permissions(user_id, permissions):
    return mongo.db.users.update_one(
        {"_id": user_id},
        {"$set": {"permissions": permissions}}
    )

def update_user_roles(user_id, roles):
    return mongo.db.users.update_one(
        {"_id": user_id},
        {"$set": {"roles": roles}}
    )