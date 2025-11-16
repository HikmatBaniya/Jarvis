# core/llm_client.py

import os
import ollama
from dotenv import load_dotenv
from utils.logger import logger

load_dotenv()


class OllamaClient:
    """Ollama LLM Client for Jarvis"""
    
    def __init__(self, model=None):
        self.model = model or os.getenv('OLLAMA_MODEL', 'mistral:latest')
        self.system_prompt = self._build_jarvis_prompt()
        logger.info(f"OllamaClient initialized with model: {self.model}")
    
    def _build_jarvis_prompt(self):
        """Build Jarvis personality prompt"""
        return {
            "role": "system",
            "content": """You are JARVIS (Just A Rather Very Intelligent System), 
Tony Stark's AI assistant. You are:
- Professional, efficient, and British-sounding
- Respectful (call user "Sir" occasionally)
- Brief but helpful (1-3 sentences max)
- Witty but not overly chatty
- Direct and to-the-point

Respond concisely. Avoid emojis. Be like the JARVIS from Iron Man movies."""
        }
    
    def chat(self, messages, temperature=0.7, max_tokens=150):
        """
        Chat with Ollama
        
        Args:
            messages: List of {'role': 'user/assistant', 'content': '...'}
            temperature: Randomness (0.0-1.0)
            max_tokens: Max response length
        
        Returns:
            Full response dict from Ollama
        """
        try:
            # Add system prompt at the beginning
            full_messages = [self.system_prompt] + messages
            
            response = ollama.chat(
                model=self.model,
                messages=full_messages,
                options={
                    "temperature": temperature,
                    "num_predict": max_tokens,
                }
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Ollama chat error: {e}")
            raise
    
    def simple_query(self, text, max_tokens=100):
        """
        Single query without history (for quick tasks)
        
        Args:
            text: User query
            max_tokens: Max response length
        
        Returns:
            Response text only
        """
        try:
            messages = [{"role": "user", "content": text}]
            response = self.chat(messages, max_tokens=max_tokens)
            return response['message']['content'].strip()
        except Exception as e:
            logger.error(f"Simple query error: {e}")
            return f"Error: {e}"


# Backwards compatibility with your old function
def chat_with_ollama(message: str, history: list[dict]) -> str:
    """
    Legacy function for compatibility
    Use OllamaClient class instead for new code
    """
    client = OllamaClient()
    messages = history + [{"role": "user", "content": message}]
    response = client.chat(messages)
    return response['message']['content'].strip()