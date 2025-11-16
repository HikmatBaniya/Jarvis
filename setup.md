# Jarvis AI Assistant - Setup Guide

Complete setup instructions for your voice-operated AI assistant.

## Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+), macOS 11+, or Windows 10+ (WSL recommended)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 10GB free space for models
- **Python**: 3.10 or higher
- **PostgreSQL**: 13 or higher

### Required Software

1. **Python 3.10+**
   ```bash
   python --version  # Should be 3.10 or higher
   ```

2. **PostgreSQL**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install postgresql postgresql-contrib
   
   # macOS
   brew install postgresql@15
   brew services start postgresql
   
   # Verify installation
   psql --version
   ```

3. **Ollama**
   ```bash
   # Linux/macOS
   curl -fsSL https://ollama.com/install.sh | sh
   
   # Verify installation
   ollama --version
   ```

4. **Audio Dependencies**
   ```bash
   # Ubuntu/Debian
   sudo apt install portaudio19-dev python3-pyaudio ffmpeg
   
   # macOS
   brew install portaudio ffmpeg
   ```

## Installation Steps

### 1. Clone and Setup Project

```bash
# Navigate to your projects directory
cd ~/Projects

# Create project directory
mkdir jarvis-ai
cd jarvis-ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Download AI Models

```bash
# Pull Mistral 7B model (this will take a few minutes)
ollama pull mistral:7b

# Verify model is available
ollama list

# Test the model
ollama run mistral:7b "Hello, how are you?"
```

### 3. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
nano .env  # or use your preferred editor
```

**Important settings to configure:**
- `DB_PASSWORD`: Set a secure password for your database
- `OLLAMA_MODEL`: Confirm it's set to `mistral:7b`
- Other settings can use defaults initially

### 4. Setup PostgreSQL Database

```bash
# Start PostgreSQL service
# Ubuntu/Debian:
sudo systemctl start postgresql
sudo systemctl enable postgresql

# macOS:
brew services start postgresql

# Run database setup script
python scripts/setup_db.py
```

When prompted, enter your PostgreSQL admin password (default is often empty or 'postgres').

### 5. Install Whisper Model

The Whisper model will be downloaded automatically on first use, but you can pre-download it:

```bash
# This happens automatically, but you can test it
python -c "from faster_whisper import WhisperModel; WhisperModel('base.en')"
```

### 6. Install Piper TTS Voice

```bash
# Piper voices are downloaded on first use
# To pre-download:
mkdir -p ~/.local/share/piper-voices
# The voice will auto-download on first TTS request
```

### 7. Verify Installation

```bash
# Test database connection
python -c "from database.connection import init_db; init_db(); print('✓ Database OK')"

# Test Ollama connection
python -c "from core.llm_client import get_llm_client; client = get_llm_client(); print('✓ Ollama OK')"

# Test configuration
python -c "from utils.config import get_config; config = get_config(); print(f'✓ Config OK: {config.agent_name}')"
```

## Project Structure Overview

```
jarvis-ai/
├── main.py                 # Main entry point (to be created)
├── core/                   # Core agent logic
│   ├── agent.py           # Main agent controller
│   ├── llm_client.py      # ✓ Ollama client
│   └── conversation.py    # Conversation management
├── voice/                  # Voice processing
│   ├── speech_to_text.py  # Whisper integration
│   ├── text_to_speech.py  # Piper TTS
│   └── audio_handler.py   # Audio I/O
├── mcp_servers/           # MCP tool servers
│   ├── system_control/    # File ops, app control
│   ├── web_automation/    # Browser control
│   ├── search/           # Web search
│   └── ...               # More servers
├── database/              # Database layer
│   ├── models.py         # ✓ Database models
│   └── connection.py     # ✓ DB connection
└── utils/                 # Utilities
    ├── config.py         # ✓ Configuration
    └── logger.py         # Logging
```

## Testing Your Setup

### Test 1: Database
```bash
python scripts/setup_db.py
# Should show: ✓ Database setup completed successfully!
```

### Test 2: Ollama
```bash
ollama run mistral:7b "Respond with: Setup test successful"
# Should get a response from the model
```

### Test 3: Python Dependencies
```bash
python -c "
import ollama
import faster_whisper
import sqlalchemy
import psycopg2
print('✓ All dependencies imported successfully')
"
```

## Common Issues & Solutions

### Issue: PostgreSQL connection refused
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql  # Linux
brew services list  # macOS

# Start if not running
sudo systemctl start postgresql  # Linux
brew services start postgresql  # macOS
```

### Issue: Ollama not found
```bash
# Verify Ollama is in PATH
which ollama

# If not found, restart terminal or add to PATH
export PATH=$PATH:/usr/local/bin
```

### Issue: PyAudio installation fails
```bash
# Install system dependencies first
# Ubuntu/Debian:
sudo apt-get install portaudio19-dev python3-dev

# macOS:
brew install portaudio

# Then retry pip install
pip install pyaudio
```

### Issue: Permission denied for audio device
```bash
# Add your user to audio group (Linux)
sudo usermod -a -G audio $USER
# Log out and back in for changes to take effect
```

## Next Steps

Once setup is complete:

1. **Create the main entry point**: `main.py`
2. **Implement the agent controller**: `core/agent.py`
3. **Build the voice pipeline**: `voice/` modules
4. **Create MCP servers**: Starting with `system_control`

## Configuration Tips

### Performance Tuning

**For faster responses:**
- Use `mistral:7b` or `llama3.1:8b` (faster, good quality)
- Set `OLLAMA_MAX_TOKENS=1024` for shorter responses
- Use Whisper `tiny.en` or `base.en` models

**For better quality:**
- Use `llama3.1:70b` (slower, excellent quality)
- Set `OLLAMA_TEMPERATURE=0.3` for more focused responses
- Use Whisper `small.en` or `medium.en` models

### Voice Settings

**Whisper model comparison:**
- `tiny.en`: Fastest, ~40MB, acceptable quality
- `base.en`: Good balance, ~150MB, good quality (recommended)
- `small.en`: Slower, ~500MB, better quality
- `medium.en`: Much slower, ~1.5GB, best quality

## Updating

```bash
# Update Python dependencies
pip install --upgrade -r requirements.txt

# Update Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull latest model version
ollama pull mistral:7b
```

## Getting Help

- Check logs in `logs/` directory
- Review database with: `psql -U jarvis_user -d jarvis_db`
- Test individual components using the test scripts
- Ensure all environment variables are set in `.env`

---

**Ready to proceed?** Next, we'll implement the core agent and voice pipeline!