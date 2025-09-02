import os
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    OPENAI_API_KEY: Optional[str] = os.getenv('OPENAI_API_KEY')
    CHUNK_SIZE: int = int(os.getenv('CHUNK_SIZE', '1000'))
    CHUNK_OVERLAP: int = int(os.getenv('CHUNK_OVERLAP', '200'))
    RETRIEVAL_K: int = int(os.getenv('RETRIEVAL_K', '3'))
    LLM_TEMPERATURE: float = float(os.getenv('LLM_TEMPERATURE', '0.7'))
    LLM_MODEL: str = os.getenv('LLM_MODEL', 'gpt-3.5-turbo')
    CORS_ORIGINS: list = ["*"]
    HOST: str = os.getenv('HOST', '0.0.0.0')
    PORT: int = int(os.getenv('PORT', '8000'))

    def validate_api_key(self):
        """Validate that OpenAI API key is present."""
        if not self.OPENAI_API_KEY:
            raise ValueError(
                "OpenAI API key not found! Please:\n"
                "1. Create a .env file in your project root\n"
                "2. Add: OPENAI_API_KEY=your_actual_api_key_here\n"
                "3. Or set it as an environment variable"
            )
        return self.OPENAI_API_KEY


settings = Settings()
