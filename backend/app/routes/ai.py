# Lets create AI routes for the app
from flask import Blueprint, jsonify, request
from db import SessionLocal
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.models import User
from ai_service import ai_greet_user, ai_trending_topic, ai_congratulate_user

ai_bp = Blueprint("ai", __name__)

@ai_bp.route("/ai/greet", methods=["GET"])
def greet_user():
    try:
        # Try to get user from token if available
        from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
        import logging
        
        name = "User"
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            
            if user_id:
                db = SessionLocal()
                user = db.query(User).filter(User.id == int(user_id)).first()
                db.close()
                name = user.name if user else "User"
        except:
            pass
        
        greeting = ai_greet_user(name)
        return jsonify({"greetings": greeting})
    except Exception as e:
        import logging
        logging.error(f"AI greet error: {e}")
        return jsonify({"greetings": "Welcome to your AI-powered todo app! Ready to be productive today?"}), 200

@ai_bp.route("/ai/topic", methods=["GET"])
def trending_topic():
    try:
        topic = ai_trending_topic()
        return jsonify({"topic": topic})
    except Exception as e:
        import logging
        logging.error(f"AI topic error: {e}")
        return jsonify({"topic": "AI and automation are transforming how we work. Stay productive with smart tools!"}), 200

@ai_bp.route("/ai/congratulate", methods=["POST"])
def congratulate():
    try:
        from flask_jwt_extended import verify_jwt_in_request
        data = request.get_json()
        task_title = data.get("task_title")
        
        if not task_title:
            return jsonify({"message":"Task title is required"}), 400
        
        name = "User"
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                db = SessionLocal()
                user = db.query(User).filter(User.id == int(user_id)).first()
                db.close()
                name = user.name if user else "User"
        except:
            pass
        
        message = ai_congratulate_user(name, task_title)
        return jsonify({"message": message})
    except Exception as e:
        import logging
        logging.error(f"AI congratulate error: {e}")
        return jsonify({"message": f"🎉 Congratulations on completing '{task_title}'! Keep up the amazing work!"}), 200