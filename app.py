from flask import Flask, render_template, request, jsonify
import subprocess
import sys
import os
import threading
from queue import Queue
import re

app = Flask(__name__)

# Global variable to hold the chatbot process
chat_process = None
response_queue = Queue()

def start_chatbot():
    global chat_process
    try:
        # Start the chatbot process
        chat_process = subprocess.Popen(
            [sys.executable, "chatbot.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True,
            encoding='utf-8'
        )
        
        # Start a thread to read chatbot responses
        threading.Thread(target=read_chatbot_output, daemon=True).start()
        
    except Exception as e:
        print(f"Failed to start chatbot: {str(e)}")

def read_chatbot_output():
    global chat_process
    while True:
        if chat_process and chat_process.stdout:
            try:
                output = chat_process.stdout.readline()
                if output:
                    # Clean up the output to remove any prompts
                    cleaned_output = re.sub(r'^You: |^Bot: ', '', output).strip()
                    if cleaned_output and not cleaned_output.startswith("🤖 Gemini Chatbot") and not cleaned_output.startswith("Bot: Goodbye!"):
                        response_queue.put(cleaned_output)
            except Exception as e:
                print(f"Error reading chatbot output: {str(e)}")
                break

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send_message', methods=['POST'])
def send_message():
    global chat_process
    user_input = request.json['message']
    
    if chat_process and chat_process.stdin:
        try:
            # Send message to chatbot
            chat_process.stdin.write(user_input + "\n")
            chat_process.stdin.flush()
            
            # Wait for response (with timeout)
            try:
                response = response_queue.get(timeout=30)
                return jsonify({'response': response})
            except:
                return jsonify({'response': "No response from chatbot. Please try again."})
                
        except Exception as e:
            return jsonify({'response': f"Error: {str(e)}"})
    
    return jsonify({'response': "Chatbot not available. Please restart the application."})

@app.route('/restart_chatbot', methods=['POST'])
def restart_chatbot():
    global chat_process
    try:
        if chat_process:
            chat_process.terminate()
        start_chatbot()
        return jsonify({'status': 'success', 'message': 'Chatbot restarted'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    start_chatbot()
    app.run(debug=True, host='0.0.0.0', port=5000)