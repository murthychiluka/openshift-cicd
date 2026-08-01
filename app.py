# app.py
from flask import Flask, jsonify, request
import os
import socket
from datetime import datetime

app = Flask(__name__)

# App version from environment
VERSION = os.environ.get('APP_VERSION', '1.0.0')
ENV     = os.environ.get('APP_ENV', 'development')

@app.route('/')
def home():
    return jsonify({
        "message"  : "Hello from OpenShift CI/CD!",
        "version"  : VERSION,
        "env"      : ENV,
        "pod"      : socket.gethostname(),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/health')
def health():
    return jsonify({
        "status"   : "healthy",
        "version"  : VERSION,
        "timestamp": datetime.now().isoformat()
    }), 200

@app.route('/ready')
def ready():
    return jsonify({
        "status": "ready"
    }), 200

@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = [
        {"id": 1, "title": "Learn OpenShift", "done": True},
        {"id": 2, "title": "Setup CI/CD",     "done": True},
        {"id": 3, "title": "Deploy to Prod",  "done": False}
    ]
    return jsonify(tasks)

@app.route('/info')
def info():
    return jsonify({
        "app"    : "OpenShift CI/CD Demo",
        "version": VERSION,
        "env"    : ENV,
        "pod"    : socket.gethostname(),
        "python" : os.popen('python3 --version').read().strip()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(
        host='0.0.0.0',
        port=port,
        debug=ENV == 'development'
    )