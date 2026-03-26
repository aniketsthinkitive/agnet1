import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent
MEMORY_DIR = BASE_DIR / "memory"
DRAFTS_DIR = BASE_DIR / "drafts"
LANGUAGE_DIR = BASE_DIR / "language"

# Memory files
USER_MD = MEMORY_DIR / "USER.md"
MEMORY_MD = MEMORY_DIR / "MEMORY.md"
SOUL_MD = MEMORY_DIR / "SOUL.md"
PHASE_STATUS = MEMORY_DIR / "phase_status.json"

# LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"
LLM_TEMPERATURE = 0.3

# TTS
TTS_VOICE_FEMALE = "pt-BR-FranciscaNeural"
TTS_VOICE_MALE = "pt-BR-AntonioNeural"

# Whisper
WHISPER_MODEL = "base"

# Audio paths
AUDIO_DIR = LANGUAGE_DIR / "audio"

# Alter ego identity (replaces persona-forge)
ALTER_EGO = {
    "name": "Travel Booking",
    "whatsapp_channel": "pousada_booking",
}
