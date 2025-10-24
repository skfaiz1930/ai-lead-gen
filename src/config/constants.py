"""
Constants and configuration for the AI Lead Generator application.

This module contains all the constant values, configurations, and default settings
used throughout the application.
"""

# API Endpoints
SERP_API_ENDPOINT = "https://serpapi.com/search.json"

# Default Search Parameters
DEFAULT_SEARCH_PARAMS = {
    "engine": "google",
    "api_key": "",  # Will be loaded from environment variables
    "num": 5,  # Number of search results to return
    "q": "{query}",  # Query template
    "location": "United States",
    "hl": "en"
}

# Industry Keywords for Classification
INDUSTRY_KEYWORDS = {
    'IT': ['tech', 'software', 'hardware', 'information technology', 'it', 'engineering', 'technologies'],
    'E-commerce': ['ecommerce', 'online store', 'retail', 'shop', 'shopping', 'e-commerce'],
    'Finance': ['finance', 'banking', 'investment', 'financial', 'money', 'capital', 'wealth'],
    'Healthcare': ['healthcare', 'medical', 'hospital', 'clinic', 'pharmacy', 'health', 'care'],
    'Design': ['design', 'creative', 'studio', 'agency', 'branding', 'graphic'],
    'Education': ['education', 'learning', 'school', 'university', 'course', 'academy'],
    'Manufacturing': ['manufacturing', 'factory', 'production', 'industrial', 'assembly'],
    'Consulting': ['consulting', 'advisor', 'strategy', 'management', 'consultancy'],
}

# NLP Settings
NLP_SETTINGS = {
    'model': 'en_core_web_sm',
    'max_length': 2000000,  # Max document length for NLP processing
    'batch_size': 1000,     # Batch size for NLP processing
}

# Request Settings
REQUEST_SETTINGS = {
    'timeout': 10,          # Request timeout in seconds
    'max_retries': 3,       # Maximum number of retries for failed requests
    'delay': 1,             # Delay between retries in seconds
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
}

# File Paths
FILE_PATHS = {
    'output_dir': 'output',
    'logs_dir': 'logs',
    'data_dir': 'data'
}

# Default Values
DEFAULTS = {
    'industry': 'IT',
    'company_size': '50-200',
    'location': 'India',
    'output_format': 'json'  # Can be 'json' or 'csv'
}

# Logging Configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
            'level': 'INFO',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'logs/app.log',
            'formatter': 'standard',
            'level': 'DEBUG',
        },
    },
    'loggers': {
        '': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True
        },
    }
}
