# ============ CONFIG FILE ============

# Import required modules
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys (loaded from environment variables)
class APIConfig:
    """API configuration settings."""
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
    APOLLO_API_KEY = os.getenv("APOLLO_API_KEY")
    LEAD_MAGIC_API_KEY = os.getenv("LEAD_MAGIC_API_KEY")
    PRESPOE_API_KEY = os.getenv("PRESPOE_API_KEY")
    CHAT_GPT_KEY = os.getenv("CHAT_GPT_KEY")

# Application settings
class AppConfig:
    """Application configuration settings."""
    DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

# Default search criteria
class SearchConfig:
    """Search configuration settings."""
    DEFAULT_INDUSTRY = os.getenv("DEFAULT_INDUSTRY", "software")
    DEFAULT_COMPANY_SIZE = os.getenv("DEFAULT_COMPANY_SIZE", "50-200")
    DEFAULT_LOCATION = os.getenv("DEFAULT_LOCATION", "India")

    @classmethod
    def get_search_criteria(cls, **overrides):
        """Get search criteria with optional overrides."""
        return {
            "industry": overrides.get("industry", cls.DEFAULT_INDUSTRY),
            "company_size": overrides.get("company_size", cls.DEFAULT_COMPANY_SIZE),
            "location": overrides.get("location", cls.DEFAULT_LOCATION),
        }

# File paths
class Paths:
    """File and directory paths."""
    OUTPUT_DIR = "output"
    LOGS_DIR = "logs"
    DATA_DIR = "data"

# Validate required configurations
if not all([
    APIConfig.GROQ_API_KEY,
    APIConfig.OPENAI_API_KEY,
    APIConfig.SERPAPI_API_KEY
]):
    raise ValueError("Missing required API keys in environment variables")

# Create necessary directories
for directory in [Paths.OUTPUT_DIR, Paths.LOGS_DIR, Paths.DATA_DIR]:
    os.makedirs(directory, exist_ok=True)