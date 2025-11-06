# The logic for CRUD operations for the tasks will be implemented here
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import SessionLocal
from models.models import Task, User
from ai_service import motivate_user

task_bp = Blueprint('tasks', __name__)

@task_bp.route("/tasks", methods=["GET"])
def get_tasks():
    db = SessionLocal()
    tasks = db.query(Task).all()
    db.close()
    return jsonify([{
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "is_completed": t.is_completed,
        "created_at": t.created_at.isoformat(),
        "due_date": t.due_date.isoformat() if t.due_date else None,
        "owner_id": t.owner_id
    } for t in tasks])

@task_bp.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    db = SessionLocal()
    
    # Check if owner_id is provided and exists
    owner_id = data.get("owner_id")
    if owner_id:
        from models.models import User
        user = db.query(User).filter(User.id == owner_id).first()
        if not user:
            db.close()
            return jsonify({"message": "User not found"}), 404
    
    # Parse due_date if provided
    due_date = None
    if data.get("due_date"):
        from datetime import datetime
        try:
            # Handle both ISO format and datetime-local format
            date_str = data.get("due_date")
            if 'T' in date_str:
                due_date = datetime.fromisoformat(date_str)
            else:
                due_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError):
            # If date parsing fails, just skip it - don't fail the whole request
            pass
    
    # Validate required fields
    if not data.get("title"):
        db.close()
        return jsonify({"message": "Title is required"}), 400
    
    new_task = Task(
        title = data.get("title"),
        description = data.get("description", ""),
        due_date = due_date,
        owner_id = owner_id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    db.close()
    return jsonify({"message": "Task created successfully", "task":{
        "id": new_task.id,
        "title": new_task.title,
        "description": new_task.description,
        "is_completed": new_task.is_completed,
        "created_at": new_task.created_at.isoformat(),
        "due_date": new_task.due_date.isoformat() if new_task.due_date else None,
        "owner_id": new_task.owner_id
    }}), 201

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    db = SessionLocal()

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        db.close()
        return jsonify({"message": "Task not found"}), 404

    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.is_completed = data.get('is_completed', task.is_completed)

    db.commit()

    ai_response = None
    if task.is_completed and task.owner_id:
        user = db.query(User).filter(User.id == task.owner_id).first()
        if user:
            try:
                ai_response = motivate_user(user.name, task.title)
            except Exception as e:
                import logging
                logging.error(f"AI motivate error: {e}")
                ai_response = f"🎉 Awesome! You completed '{task.title}'! Keep up the great work!"
    elif task.is_completed:
        ai_response = f"✅ Task '{task.title}' marked as complete! Great job!"
    
    db.close()
    return jsonify({
        "message": "Task updated successfully!",
        "ai_response": ai_response
    }), 200


@task_bp.route("/tasks/<int:task_id>", methods = ["DELETE"])
def delete_task(task_id):
    db = SessionLocal()
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        db.close()
        return jsonify({"message": "Task not found"}), 404

    db.delete(task)
    db.commit()
    db.close()
    return jsonify({"message":"Task deleted successfully"})