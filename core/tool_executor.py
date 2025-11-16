from mcp_servers.web_search import WebSearchTool
from mcp_servers.wikipedia_search import WikipediaTool
from utils.logger import logger

class ToolExecutor: 
    """Execute tools requested by LLM"""
    def __init__(self):
        self.web_search = WebSearchTool()
        self.wikipedia = WikipediaTool()
        logger.info("ToolExecutor initialized")
    
    def execute(self, tool_name: str, arguments: dict) -> str: 
        """
        Execute a tool 

        Args: 
           tool_name: Name of tool to execute 
           arguments: Tool arguments 
        
           Returns: 
            Tool result as string
        """
        try: 
            logger.info(f"Executing tool: {tool_name} with args: {arguments}")
            if tool_name == "web_search":
                query = arguments.get("query","")
                return self.web_search.search(query)
            
            elif tool_name == "wikipedia_search":
                query = arguments.get("query","")
                return self.wikipedia.search(query)
            
            else: 
                return f"unknown tool: {tool_name}"
            
        except Exception as e: 
            logger.error(f"Tool execution error: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return f"Tool execution failed: {str(e)}"
        
    def parse_and_execute(self, tool_calls) -> list:
        """
        Parse and execute tool calls from Groq
        
        Args:
            tool_calls: List of tool call dicts
            
        Returns:
            List of tool results in message format
        """
        results = []
        
        for tool_call in tool_calls:
            try:
                logger.info(f"Raw tool call: {tool_call}")  # â† ADD THIS
                
                # Extract function info
                function = tool_call.get('function', {})
                tool_name = function.get('name', '')
                arguments_str = function.get('arguments', '{}')
                tool_call_id = tool_call.get('id', '')  # â† Critical ID
                
                # Parse JSON string to dict
                import json
                if isinstance(arguments_str, str):
                    arguments = json.loads(arguments_str)
                else:
                    arguments = arguments_str
                
                logger.info(f"Parsed tool: {tool_name} | Args: {arguments} | ID: {tool_call_id}")
                
                # Execute tool
                result = self.execute(tool_name, arguments)
                
                # Format result as message
                results.append({
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "name": tool_name,
                    "content": result
                })
                
            except Exception as e:
                logger.error(f"Error parsing tool call: {e}")
                import traceback
                traceback.print_exc()
                
                tool_name = tool_call.get('function', {}).get('name', 'unknown')
                results.append({
                    "role": "tool",
                    "tool_call_id": tool_call_id,  # â† FIXED: Use stored ID
                    "name": tool_name,
                    "content": f"Error: {str(e)}"
                })
        
        return results