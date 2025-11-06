# lets setup the authentication routes

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from db import SessionLocal
from models.models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"message":"All fields are required"}), 400
    db = SessionLocal()
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        db.close()
        return jsonify({"message":"User already exists"}), 400

    hashed_pw = generate_password_hash(password)
    new_user = User(name=name, email=email, password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()

    return jsonify({"message":"User created successfully", "user": {"id": new_user.id, "name": new_user.name, "email": new_user.email}}), 201 


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message":"All fields are required"}), 400

    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    if not user or not check_password_hash(user.password, password):
        db.close()
        return jsonify({"message":"Invalid credentials"}), 401

    access_token = create_access_token(identity=user.id)
    db.close()
    return jsonify({"message": "Login Successful!", "access_token": access_token}), 200

@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()
    db.close()
    if not user:
        return jsonify({"message":"User not found"}), 404
    
    return jsonify({"id": user.id, "name": user.name, "email": user.email})