from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from db import SessionLocal
from models.models import Task, User
from ai_service import reminder_message
import logging

scheduler = BackgroundScheduler()
scheduler.start()

def check_upcoming_tasks():
    """Check for tasks due in the next 24 hours and send reminders"""
    db = SessionLocal()
    try:
        tomorrow = datetime.now() + timedelta(days=1)
        upcoming_tasks = db.query(Task).filter(
            Task.due_date <= tomorrow,
            Task.due_date >= datetime.now(),
            Task.is_completed == False
        ).all()
        
        for task in upcoming_tasks:
            if task.owner:
                message = reminder_message(task.owner.name, task.title, task.due_date)
                logging.info(f"Reminder for {task.owner.name}: {message}")
                # Here you could send email, push notification, etc.
                
    except Exception as e:
        logging.error(f"Error in reminder service: {e}")
    finally:
        db.close()

def start_reminder_service():
    """Start the reminder scheduler"""
    # Check for reminders every hour
    scheduler.add_job(
        func=check_upcoming_tasks,
        trigger="interval",
        hours=1,
        id='reminder_job'
    )
    logging.info("Reminder service started")

def stop_reminder_service():
    """Stop the reminder scheduler"""
    scheduler.shutdown()
    logging.info("Reminder service stopped")