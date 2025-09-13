import os
import google.generativeai as genai
from dotenv import load_dotenv
import sys
import io

# Fix Unicode encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load API Key from .env
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("⚠️ GEMINI_API_KEY not found. Put it in .env file.")

# Configure Gemini
genai.configure(api_key=API_KEY)

# Choose a model
model = genai.GenerativeModel("gemini-2.5-flash")

print("🤖 Gemini Chatbot (type 'exit' to quit)")
chat = model.start_chat()

while True:
    try:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Bot: Goodbye! 👋")
            break

        response = chat.send_message(user_input)
        print("Bot:", response.text)
    except Exception as e:
        print(f"Error: {str(e)}")