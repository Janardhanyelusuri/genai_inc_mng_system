import os
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER", "janardhan")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "MySecret123")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "incident_db2")

DATABASE_URL =os.getenv("DATABASE_URL",f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
) 
# Google Generative AI Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# LLM Configuration
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.0-flash-exp")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))

# ChromaDB Configuration
CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_db")

# FIX: Use absolute path for KB file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_FILE = os.path.join(BASE_DIR, "kb_manager", "knowledge_base.txt")

# Session Configuration
SESSION_TIMEOUT = 3600  # 1 hour

print(f"🔧 Config loaded - KB_FILE: {KB_FILE}")
print(f"🔧 Config loaded - CHROMA_DIR: {CHROMA_DIR}")