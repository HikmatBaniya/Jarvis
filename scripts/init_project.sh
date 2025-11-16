#!/bin/bash

# Jarvis AI Assistant - Project Initialization Script
# This script sets up the complete project structure

set -e  # Exit on error

echo "=========================================="
echo "Jarvis AI Assistant - Project Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Create main directory structure
echo "Creating directory structure..."

directories=(
    "core"
    "voice"
    "mcp_servers/system_control"
    "mcp_servers/web_automation"
    "mcp_servers/search"
    "mcp_servers/productivity"
    "mcp_servers/media"
    "mcp_servers/code_assistant"
    "database/migrations/versions"
    "utils"
    "prompts/templates"
    "rag"
    "tests"
    "scripts"
    "logs"
    "data/chroma_db"
    "data/documents"
    "data/models"
)

for dir in "${directories[@]}"; do
    mkdir -p "$dir"
    touch "$dir/__init__.py" 2>/dev/null || true
done

print_status "Directory structure created"

# Create .gitignore
echo "Creating .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# Environment
.env
.env.local

# Database
*.db
*.sqlite3

# Logs
logs/*.log
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Models and data
data/models/*
!data/models/.gitkeep
data/chroma_db/*
!data/chroma_db/.gitkeep

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/

# Distribution
build/
dist/
*.egg-info/
EOF

print_status ".gitignore created"

# Create README.md
echo "Creating README.md..."
cat > README.md << 'EOF'
# Jarvis AI Assistant

A voice-operated AI assistant powered by local LLM (Ollama) with MCP server integration.

## Features

- 🎤 Voice-operated (Speech-to-Text & Text-to-Speech)
- 🤖 Local LLM powered by Ollama (Mistral 7B)
- 🔧 Extensible MCP server architecture
- 💾 PostgreSQL database for memory and history
- 🔍 Web search and automation capabilities
- 📝 RAG support for document querying
- 🎯 Multi-tool orchestration

## Quick Start

See [SETUP.md](SETUP.md) for detailed setup instructions.

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup database
python scripts/setup_db.py

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings

# 5. Run Jarvis
python main.py
```

## Architecture

```
User Voice → Whisper STT → Agent (Ollama) → MCP Servers → TTS → Audio Output
                              ↓
                         PostgreSQL DB
```

## Documentation

- [Setup Guide](SETUP.md) - Complete installation instructions
- [Configuration](config.yaml) - Configuration options
- [MCP Servers](mcp_servers/README.md) - Available tools and capabilities

## License

MIT License - See LICENSE file for details
EOF

print_status "README.md created"

# Create placeholder files with basic structure
echo "Creating placeholder files..."

# Main entry point
cat > main.py << 'EOF'
"""
Jarvis AI Assistant - Main Entry Point
"""
import asyncio
from utils.logger import setup_logger
from utils.config import get_config
from database.connection import init_db
from core.llm_client import get_llm_client

logger = setup_logger(__name__)


async def main():
    """Main application entry point"""
    config = get_config()
    logger.info(f"Starting {config.agent_name}...")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return
    
    # Initialize LLM client
    try:
        llm_client = get_llm_client()
        logger.info(f"LLM client initialized: {llm_client.model}")
    except Exception as e:
        logger.error(f"LLM client initialization failed: {e}")
        return
    
    logger.info(f"{config.agent_name} is ready!")
    logger.info("Press Ctrl+C to exit")
    
    # TODO: Start voice interface
    # TODO: Start agent main loop
    
    try:
        # Keep running
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down...")


if __name__ == "__main__":
    asyncio.run(main())
EOF

print_status "main.py created"

# Create logger utility
cat > utils/logger.py << 'EOF'
"""
Logging configuration
"""
import sys
from loguru import logger
from pathlib import Path


def setup_logger(name: str = None):
    """Setup and configure logger"""
    
    # Remove default handler
    logger.remove()
    
    # Add console handler
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    # Add file handler
    log_path = Path("logs") / "jarvis.log"
    logger.add(
        log_path,
        rotation="100 MB",
        retention="30 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG"
    )
    
    return logger
EOF

print_status "logger.py created"

# Create .gitkeep files
touch logs/.gitkeep
touch data/models/.gitkeep
touch data/chroma_db/.gitkeep
touch data/documents/.gitkeep

print_status "Placeholder files created"

echo ""
echo "=========================================="
echo -e "${GREEN}✓ Project structure created successfully!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Create and activate virtual environment:"
echo "     python -m venv venv"
echo "     source venv/bin/activate"
echo ""
echo "  2. Install dependencies:"
echo "     pip install -r requirements.txt"
echo ""
echo "  3. Setup environment:"
echo "     cp .env.example .env"
echo "     # Edit .env with your settings"
echo ""
echo "  4. Install Ollama and pull Mistral model:"
echo "     curl -fsSL https://ollama.com/install.sh | sh"
echo "     ollama pull mistral:7b"
echo ""
echo "  5. Setup database:"
echo "     python scripts/setup_db.py"
echo ""
echo "  6. Run Jarvis:"
echo "     python main.py"
echo ""
echo "See SETUP.md for detailed instructions."
echo ""