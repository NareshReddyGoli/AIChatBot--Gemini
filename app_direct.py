from flask import Flask, render_template, request, jsonify
import os
import google.generativeai as genai
from dotenv import load_dotenv
import threading

app = Flask(__name__)

# Load API Key from .env
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("⚠️ GEMINI_API_KEY not found. Put it in .env file.")

# Configure Gemini
genai.configure(api_key=API_KEY)

# Choose a model
model = genai.GenerativeModel("gemini-2.5-flash")

# Global chat session
chat = model.start_chat()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send_message', methods=['POST'])
def send_message():
    try:
        user_input = request.json['message']
        
        # Send message to Gemini
        response = chat.send_message(user_input)
        
        return jsonify({'response': response.text})
                
    except Exception as e:
        return jsonify({'response': f"Error: {str(e)}"})

@app.route('/restart_chatbot', methods=['POST'])
def restart_chatbot():
    global chat
    try:
        chat = model.start_chat()
        return jsonify({'status': 'success', 'message': 'Chatbot restarted'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)