#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify, session
import os
import uuid
import json
from pathlib import Path
from datetime import datetime
import openai

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = os.environ.get('FLASK_SECRET_KEY') or os.urandom(24)

BASE_DIR = Path(__file__).parent
HIST_DIR = BASE_DIR / 'histories'
HIST_DIR.mkdir(exist_ok=True)

openai.api_key = os.environ.get('OPENAI_API_KEY')

SYSTEM_PROMPT = "You are a helpful assistant."

def _history_path(sid: str) -> Path:
    return HIST_DIR / f"{sid}.json"

def load_history(sid: str):
    p = _history_path(sid)
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            return []
    return []

def save_history(sid: str, messages):
    _history_path(sid).write_text(json.dumps(messages, indent=2, ensure_ascii=False))

@app.route('/')
def index():
    if 'sid' not in session:
        session['sid'] = str(uuid.uuid4())
    return render_template('index.html')

@app.route('/api/history', methods=['GET'])
def get_history():
    sid = session.get('sid')
    if not sid:
        return jsonify([])
    return jsonify(load_history(sid))

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    prompt = (data.get('prompt') or '').strip()
    if not prompt:
        return jsonify({'error': 'empty prompt'}), 400

    sid = session.get('sid') or str(uuid.uuid4())
    session['sid'] = sid

    messages = load_history(sid)
    user_msg = {'role': 'user', 'content': prompt, 'time': datetime.utcnow().isoformat()}
    messages.append(user_msg)

    assistant_text = ''
    try:
        chat_messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
        for m in messages:
            chat_messages.append({'role': m.get('role', 'user'), 'content': m.get('content', '')})

        resp = openai.ChatCompletion.create(model='gpt-3.5-turbo', messages=chat_messages)
        assistant_text = resp['choices'][0]['message']['content'].strip()
    except Exception as e:
        assistant_text = f"Error from OpenAI API: {e}"

    assistant_msg = {'role': 'assistant', 'content': assistant_text, 'time': datetime.utcnow().isoformat()}
    messages.append(assistant_msg)
    save_history(sid, messages)

    return jsonify({'assistant': assistant_text})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
