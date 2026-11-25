from flask import Blueprint, request, jsonify
from services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__)

@auth_bp.post('/login')
def login():
    return jsonify(token=AuthService.login(request.get_json(silent=True))), 200
