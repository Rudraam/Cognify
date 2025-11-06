import os 
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Greet user dynamically
def ai_greet_user(name: str):
    prompt = f"Write a short, warm greeting for {name} to start their productive AI-powered day."
    response = client.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()

# Suggest a daily trending topic for Tech
def ai_trending_topic():
    prompt = (
        "Give one trending topic from AI or IT world in 2-3 lines summary."
        "Make it short, factual, and easy to read."
    )
    response = client.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()

# Congratulate user when task is completed
def ai_congratulate_user(name: str, task_title: str):
    prompt = (
        f"Congratulate {name} for completing the task '{task_title}'."
        "Add a motivational quote about consistency and productivity."
    )
    response = client.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()

def motivate_user(name: str, task_title: str):
    prompt = (
        f"Motivate {name} to complete the task '{task_title}'."
        "Add a motivational quote about consistency and productivity."
    )
    response = client.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()

def reminder_message(name: str, task_title: str, due_date):
     return f"Hi {name}, reminder: '{task_title}' is due on {due_date.strftime('%b %d')}. Stay focused!"