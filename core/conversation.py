import os
import ollama
from dotenv import load_dotenv

load_dotenv()  # actually call it

def chat_with_ollama(message, history):
    model = os.getenv('OLLAMA_MODEL', 'mistral:latest')

    # messages is just history + current user message
    messages = history + [
        {'role': 'user', 'content': message}
    ]

    response = ollama.chat(model=model, messages=messages)

    # correct key
    return response['message']['content']
