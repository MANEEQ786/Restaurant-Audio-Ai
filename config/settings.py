import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent


class Config:
    
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "config/aiml-365220-8d7c485222ee 3.json")
    GOOGLE_PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID", "aiml-365220")
    GOOGLE_LOCATION = os.getenv("GOOGLE_LOCATION", "us-central1")
    
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
    
    
    TTS_VOICE = os.getenv("TTS_VOICE", "en-US-Neural2-C")
    TTS_LANGUAGE_CODE = "en-US"
    AUDIO_FORMAT = os.getenv("AUDIO_FORMAT", "mp3")
    SPEAKING_RATE = float(os.getenv("SPEAKING_RATE", "1.0"))
    PITCH = float(os.getenv("PITCH", "0.0"))
    VOLUME_GAIN_DB = float(os.getenv("VOLUME_GAIN_DB", "0.0"))
    
    
    DATA_DIR = PROJECT_ROOT / os.getenv("DATA_DIR", "data/input")
    OUTPUT_DIR = PROJECT_ROOT / os.getenv("OUTPUT_DIR", "outputs/audio")
    AUDIO_DIR = OUTPUT_DIR
    LOGS_DIR = PROJECT_ROOT / os.getenv("LOGS_DIR", "outputs/logs")
    PROCESSED_DIR = PROJECT_ROOT / "data/processed"
    
    MENU_AUDIO_DIR = OUTPUT_DIR / "menu"
    ANNOUNCEMENTS_AUDIO_DIR = OUTPUT_DIR / "announcements"
    
    
    MENU_FILE = DATA_DIR / "menu.json"
    ANNOUNCEMENTS_FILE = DATA_DIR / "announcements.json"
    
    
    GEMINI_TEMPERATURE = 0.7
    GEMINI_TOP_P = 0.95
    GEMINI_TOP_K = 40
    GEMINI_MAX_OUTPUT_TOKENS = 1024
    
    GEMINI_SAFETY_SETTINGS = {
        "HARM_CATEGORY_HARASSMENT": "BLOCK_NONE",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_NONE",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_NONE",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_NONE",
    }
    
    
    MONITOR_INTERVAL = 2
    DEBOUNCE_DELAY = 2
    
    ENABLE_RETRY = True
    MAX_RETRIES = 3
    RETRY_DELAY = 2
    
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE = LOGS_DIR / "restaurant_audio_ai.log"
    
    
    @classmethod
    def validate(cls):
        errors = []
        if not cls.GOOGLE_APPLICATION_CREDENTIALS:
            errors.append(
                "GOOGLE_APPLICATION_CREDENTIALS is not set. "
                "Please set path to service account JSON file."
            )
        
        if not cls.GOOGLE_PROJECT_ID:
            errors.append("GOOGLE_PROJECT_ID is not set. Please add it to .env file.")
        
        if errors:
            raise ValueError(
                "Configuration validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
            )
        
        return True
    
    @classmethod
    def create_directories(cls):
        directories = [
            cls.DATA_DIR,
            cls.OUTPUT_DIR,
            cls.LOGS_DIR,
            cls.PROCESSED_DIR,
            cls.MENU_AUDIO_DIR,
            cls.ANNOUNCEMENTS_AUDIO_DIR,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def print_config(cls):
        print("\n" + "="*60)
        print("🔧 Restaurant Audio AI - Configuration")
        print("="*60)
        print(f"Vertex AI Project: {cls.GOOGLE_PROJECT_ID}")
        print(f"Vertex AI Location: {cls.GOOGLE_LOCATION}")
        print(f"Gemini Model: {cls.GEMINI_MODEL}")
        print(f"TTS Voice: {cls.TTS_VOICE}")
        print(f"Audio Format: {cls.AUDIO_FORMAT}")
        print(f"Data Directory: {cls.DATA_DIR}")
        print(f"Output Directory: {cls.OUTPUT_DIR}")
        print(f"GCP Credentials: {'✅' if cls.GOOGLE_APPLICATION_CREDENTIALS else '❌'}")
        print("="*60 + "\n")

Config.create_directories()

