import wikipedia  # â† Changed this line
from utils.logger import logger


class WikipediaTool: 
    """Search Wikipedia"""

    def __init__(self):
        # Set language to English
        wikipedia.set_lang("en")
        logger.info("WikipediaTool initialized")

    def search(self, query: str) -> str: 
        """
        Search Wikipedia for information 

        Args: 
            query: Topic to search 
        
        Returns: 
            Summary of Wikipedia page
        """
        try: 
            logger.info(f"Wikipedia search: {query}")
            
            # Search and get page
            page = wikipedia.page(query, auto_suggest=True)

            # Get summary (first 1000 chars)
            summary = page.summary[:1000]

            output = f"Wikipedia: {page.title}\n\n"
            output += summary

            if len(page.summary) > 1000: 
                output += "...\n\n"
            
            output += f"\nFull article: {page.url}"

            logger.info(f"Found Wikipedia page: {page.title}")
            return output
            
        except wikipedia.exceptions.DisambiguationError as e:
            # Multiple results found
            options = e.options[:5]
            return f"Multiple results found for '{query}'. Did you mean: {', '.join(options)}?"
            
        except wikipedia.exceptions.PageError:
            return f"No Wikipedia page found for '{query}'."
            
        except Exception as e: 
            logger.error(f"Wikipedia search error: {e}")
            return f"Wikipedia search failed: {str(e)}"
        
# Tool definition for Groq (simplified format)
WIKI_TOOL_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "wikipedia_search",
            "description": "Search Wikipedia for detailed information about a topic. Use this for encyclopedic knowledge, historical facts, or detailed explanations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The topic to search on Wikipedia"
                    }
                },
                "required": ["query"]
            }
        }
    }
]