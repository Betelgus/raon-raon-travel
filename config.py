import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Load from environment variables only
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-for-development')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')
    
    # Optional: Keep for fallback
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    @classmethod
    def validate(cls):
        """Validate required environment variables"""
        required = ['GROQ_API_KEY']
        missing = [var for var in required if not getattr(cls, var)]
        
        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Please create a .env file with these variables.\n"
                "Copy env.example to .env and fill in your values."
            )
        return True