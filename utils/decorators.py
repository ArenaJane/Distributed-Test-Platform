from functools import wraps
from flask import request, jsonify
from services.auth_service import verify_token

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'msg': 'Token is missing'}), 401

        if not auth_header.startswith("Bearer "):
            return jsonify({'msg': 'Invalid token format'}), 401

        token = auth_header.split()[1]

        if not verify_token(token):
            return jsonify({'msg': 'Invalid or expired token'}), 401

        return func(*args, **kwargs)

    return wrapper