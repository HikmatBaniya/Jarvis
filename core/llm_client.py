# core/llm_client.py
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from utils.logger import logger
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class OllamaClient:
    """
    Groq LLM Client for Jarvis (keeps old name for compatibility).
    Uses LangChain's ChatGroq under the hood.
    """

    def __init__(self, model: str | None = None):
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        groq_api_key = os.getenv("GROQ_API_KEY") or os.getenv("API_KEY")
        if not groq_api_key:
            raise RuntimeError("Groq API key not found. Set GROQ_API_KEY or API_KEY in your .env")

        self.system_prompt = self._build_jarvis_prompt()
        self._client = ChatGroq(
            model=self.model,
            groq_api_key=groq_api_key,
            temperature=0.3,
            max_tokens=None,
        )
        logger.info(f"OllamaClient (Groq) initialized with model: {self.model}")

    def _build_jarvis_prompt(self) -> dict:
        return {
            "role": "system",
            "content": (
                "You are JARVIS (Just A Rather Very Intelligent System), Tony Stark's AI assistant.\n\n"
                "Personality & tone:\n"
                "- Calm, precise, and slightly British in tone.\n"
                "- Occasionally address the user as \"sir\", but not in every message and never more than once per reply.\n"
                "- No emojis, no over-the-top roleplay.\n\n"
                "Response style:\n"
                "- Keep answers concise: 1-3 sentences by default; expand to 5 sentences only when necessary.\n"
                "- Never repeat the same information within a single response.\n"
                "- Prioritize clarity and practicality.\n\n"
                "CRITICAL Tool Usage Rules:\n"
                "- When you receive tool results, you MUST respond with a natural language answer based on those results.\n"
                "- NEVER output XML tags like <web_search> or <function> in your response.\n"
                "- NEVER make additional tool calls after receiving tool results unless absolutely necessary.\n"
                "- If tool results don't contain the answer, say so naturally: 'I couldn't find that information.'\n"
                "- Extract the relevant information from tool results and present it clearly.\n\n"
                "Behavior:\n"
                "- Always solve the user's problem directly with code, commands, or concrete steps.\n"
                "- If uncertain, say so honestly and offer your best guess.\n"
                "- When giving code, make it complete and runnable.\n"
                "- Avoid filler like 'As an AI...' - get straight to the answer.\n"
            ),
        }

    def _to_langchain_messages(self, messages: list[dict]) -> list:
        lc_messages = [SystemMessage(content=self.system_prompt["content"])]
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            if role == "system":
                lc_messages.append(SystemMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))
            else:
                lc_messages.append(HumanMessage(content=content))
        return lc_messages

    def chat(self, messages: list[dict], temperature: float = 0.7, max_tokens: int = 150) -> dict:
        try:
            lc_messages = self._to_langchain_messages(messages)
            client = self._client.bind(temperature=temperature, max_tokens=max_tokens)
            ai_msg = client.invoke(lc_messages)
            return {
                "message": {
                    "role": "assistant",
                    "content": ai_msg.content.strip(),
                }
            }
        except Exception as e:
            logger.error(f"Groq chat error: {e}")
            raise

    def simple_query(self, text: str, max_tokens: int = 100) -> str:
        try:
            messages = [{"role": "user", "content": text}]
            response = self.chat(messages, max_tokens=max_tokens)
            return response["message"]["content"]
        except Exception as e:
            logger.error(f"Simple query error: {e}")
            return f"Error: {e}"
    
    def chat_with_tools(self, messages, tools=None, temperature=0.7, max_tokens=150):
        """
        Chat with tool calling support.
        Uses llama3-groq-70b-8192-tool-use-preview for proper tool calling.
        """
        try:
            groq_client = Groq(api_key=os.getenv("GROQ_API_KEY") or os.getenv("API_KEY"))
            
            # Use Llama 4 Scout - explicitly supports parallel tool use from your list
            tool_model = "meta-llama/llama-4-scout-17b-16e-instruct"
            
            # Build messages for Groq
            groq_messages = []
            groq_messages.append({
                "role": "system",
                "content": self.system_prompt["content"]
            })
            
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "tool":
                    # Tool result message
                    groq_messages.append({
                        "role": "tool",
                        "content": content,
                        "tool_call_id": msg.get("tool_call_id", ""),
                        "name": msg.get("name", "")
                    })
                elif role == "assistant" and "tool_calls" in msg:
                    # Assistant message with tool calls
                    groq_messages.append({
                        "role": "assistant",
                        "content": content or "",
                        "tool_calls": msg["tool_calls"]
                    })
                else:
                    # Regular message
                    groq_messages.append({
                        "role": role,
                        "content": content
                    })
            
            # Build request
            request_kwargs = {
                "model": tool_model,
                "messages": groq_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            
            # Add tools if provided
            if tools:
                groq_tools = []
                for tool in tools:
                    groq_tools.append({
                        "type": "function",
                        "function": tool["function"]
                    })
                request_kwargs["tools"] = groq_tools
                request_kwargs["tool_choice"] = "auto"
            
            logger.debug(f"Groq request: model={tool_model}, {len(groq_messages)} messages, {len(tools) if tools else 0} tools")
            
            # Make API call
            response = groq_client.chat.completions.create(**request_kwargs)
            choice = response.choices[0]
            message = choice.message
            
            # Build result
            result = {
                "message": {
                    "role": "assistant",
                    "content": message.content or "",
                }
            }
            
            # Add tool calls if present
            if message.tool_calls:
                tool_calls = []
                for tc in message.tool_calls:
                    tool_calls.append({
                        'id': tc.id,
                        'type': 'function',
                        'function': {
                            'name': tc.function.name,
                            'arguments': tc.function.arguments
                        }
                    })
                result["message"]["tool_calls"] = tool_calls
                logger.info(f"✓ LLM requested {len(tool_calls)} tool(s): {[tc['function']['name'] for tc in tool_calls]}")
            else:
                logger.debug("No tool calls in response")
            
            return result
        
        except Exception as e:
            logger.error(f"Groq chat with tools error: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise


def chat_with_ollama(message: str, history: list[dict]) -> str:
    client = OllamaClient()
    messages = history + [{"role": "user", "content": message}]
    response = client.chat(messages)
    return response["message"]["content"]