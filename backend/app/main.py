# Lets create an app for to-do list powered by AI

from flask import Flask, jsonify, send_from_directory, send_file
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import os
from db import init_db
from routes.tasks import task_bp
from routes.auth_routes import auth_bp
from routes.ai import ai_bp
from reminder_service import start_reminder_service
import os
import logging

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "supersecretjwtkey")
jwt = JWTManager(app)

# Register API routes first
@app.route("/api/")
def api_home():
    return jsonify({"message":"AI to-do app Backend running"})

@app.route("/test")
def test_route():
    static_folder = os.path.join(os.path.dirname(__file__), 'static')
    return f"Static folder: {static_folder}<br>Exists: {os.path.exists(static_folder)}<br>Files: {os.listdir(static_folder) if os.path.exists(static_folder) else 'Not found'}"

app.register_blueprint(task_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(ai_bp, url_prefix='/api')

# Custom 404 handler for React Router
@app.errorhandler(404)
def not_found(error):
    # Get the requested path
    from flask import request
    path = request.path.lstrip('/')
    
    # Skip API routes
    if path.startswith('api/'):
        return jsonify({"error": "API route not found"}), 404
    
    # Skip test route
    if path == 'test':
        return jsonify({"error": "Route not found"}), 404
    
    # For all other 404s, serve React app
    try:
        return send_from_directory(app.static_folder, 'index.html')
    except Exception as e:
        return f"Error serving React app: {e}", 500

# Catch-all route for React Router
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_react(path):
    # Skip API and test routes - let them 404 naturally
    if path.startswith('api/') or path == 'test':
        from flask import abort
        abort(404)
    
    # Serve static files (CSS, JS, images)
    if path and '.' in path:
        try:
            return send_from_directory(app.static_folder, path)
        except:
            pass
    
    # For all other routes, serve React app
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
    start_reminder_service()
    app.run(host="0.0.0.0",port=5000)