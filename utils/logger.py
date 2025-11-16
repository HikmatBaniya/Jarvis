# core/logger.py

import logging
import os
from logging.handlers import RotatingFileHandler

# Folder for log files
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "jarvis.log")

# Create a logger for the app
logger = logging.getLogger("jarvis")

# Set the minimum level you want to capture
logger.setLevel(logging.INFO)

# Avoid adding handlers multiple times if this module is imported repeatedly
if not logger.handlers:
    # File handler (rotating, so it doesn't grow forever)
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,  # ~1MB per log file
        backupCount=5,       # keep up to 5 old log files
        encoding="utf-8",
    )

    # Console handler (optional, to still see logs in terminal)
    console_handler = logging.StreamHandler()

    # Log line format
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
