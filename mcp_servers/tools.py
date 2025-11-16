# mcp_servers/tools.py
"""
Combined tool definitions for Jarvis
"""
from mcp_servers.web_search import WEB_TOOL_DEFINITION
from mcp_servers.wikipedia_search import WIKI_TOOL_DEFINITION

# Combine all tool definitions
TOOL_DEFINITIONS = WEB_TOOL_DEFINITION + WIKI_TOOL_DEFINITION