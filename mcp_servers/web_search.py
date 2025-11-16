"""
MCP Tools for Jarvis 
Web Search and information retrieval 
"""

from ddgs import DDGS
from utils.logger import logger

class WebSearchTool:
    """Search the web using DuckDuckGo"""

    def __init__(self):
        self.ddgs = DDGS()
        logger.info("WebSearchTool initialized")

    def search(self, query: str, max_results: int = 5) -> str: 
        """
        Search the web for information
         Args: 
            query: Search query 
            max_results: Number of results to return 
        Returns: 
            Formatted search results as string
        """
        try: 
            logger.info(f"Web search: {query}")
            results = self.ddgs.text(query, max_results = max_results)

            if not results: 
                return "No results found"
            
            # Format results
            output = f"Search results for '{query}':\n\n"

            for i, result in enumerate(results, 1):
                title = result.get('title','No title')
                snippet = result.get('body','No description')
                url = result.get('href','')

                output += f"{i}. {title}\n"
                output += f"  {snippet}\n"
                output += f" {url}\n\n"

            logger.info(f"Found {len(results)} results")
            return output 
        except Exception as e: 
            logger.error(f"Web search error: {e}")
            return f"Search failed: {str(e)}"
        


WEB_TOOL_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the internet for current information, news, or any topic. Use this when you need up-to-date information or facts you don't know.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    }
                },
                "required": ["query"]
            }
        }
    }
]