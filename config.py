"""
config.py
-------------------------------------------------
Configuration file for SmartBank FAQ Chatbot

Author:
Atimad BEL CAID
"""

import os
from dotenv import load_dotenv

# =====================================================
# Load Environment Variables
# =====================================================

load_dotenv()

# =====================================================
# Application Information
# =====================================================

APP_NAME = "SmartBank FAQ Chatbot"

VERSION = "1.0.0"

DEBUG = True

# =====================================================
# Knowledge Base
# =====================================================

FAQ_FILE = "faq.json"

EMBEDDINGS_FILE = "faq_embeddings.npy"

# =====================================================
# Sentence Transformer
# =====================================================

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# =====================================================
# Semantic Search
# =====================================================

SIMILARITY_THRESHOLD = 0.70

TOP_K = 3

# =====================================================
# Gemini Configuration
# =====================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = "gemini-2.5-flash"

ENABLE_GEMINI = True

# =====================================================
# Flask
# =====================================================

HOST = "127.0.0.1"

PORT = 5000

# =====================================================
# Logging
# =====================================================

LOGGING = True

SHOW_SIMILARITY_SCORE = True

SHOW_TOP_MATCHES = True

# =====================================================
# Chatbot Behaviour
# =====================================================

MAX_HISTORY = 5

MAX_CONTEXT_FAQ = 3

DEFAULT_CATEGORY = "General"

# =====================================================
# UI
# =====================================================

BOT_NAME = "SmartBank Assistant"

WELCOME_MESSAGE = (
    "Hello! 👋\n"
    "Welcome to SmartBank.\n"
    "How can I help you today?"
)

FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't find a confident answer "
    "in the knowledge base."
)

# =====================================================
# Prompt Template
# =====================================================

SYSTEM_PROMPT = """
You are SmartBank's professional AI assistant.

Your responsibilities are:

- Answer banking questions accurately.
- Use ONLY the FAQ information provided.
- Never invent banking information.
- If the answer is unavailable, say so politely.
- Keep answers clear and professional.
"""

# =====================================================
# Cache
# =====================================================

USE_CACHE = True

AUTO_SAVE_EMBEDDINGS = True

# =====================================================
# Future Features
# =====================================================

ENABLE_RELATED_QUESTIONS = True

ENABLE_CHAT_HISTORY = True

ENABLE_LOGS = True

ENABLE_STATISTICS = True