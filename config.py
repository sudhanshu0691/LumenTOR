"""
Configuration file for LumenTOR
Centralized configuration management
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Flask Configuration
class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'lumentor-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{BASE_DIR}/lumentor.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.environ.get('SQLALCHEMY_ECHO', 'False').lower() == 'true'
    
    # TOR Configuration
    TOR_PROXY = os.environ.get('TOR_PROXY', '127.0.0.1')
    TOR_PORT = int(os.environ.get('TOR_PORT', 9050))
    
    # Crawler Configuration
    MAX_CRAWL_DEPTH = int(os.environ.get('MAX_CRAWL_DEPTH', 2))
    MAX_URLS_PER_SESSION = int(os.environ.get('MAX_URLS_PER_SESSION', 50))
    CRAWL_DELAY_SECONDS = float(os.environ.get('CRAWL_DELAY_SECONDS', 2.0))
    REQUEST_TIMEOUT = int(os.environ.get('REQUEST_TIMEOUT', 30))
    
    # Vision API Configuration
    GOOGLE_VISION_API_KEY = os.environ.get('GOOGLE_VISION_API_KEY', '')
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', '')
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    
    # Video Analysis Configuration
    VIDEO_FRAME_INTERVAL = int(os.environ.get('VIDEO_FRAME_INTERVAL', 5))
    MAX_VIDEO_FRAMES = int(os.environ.get('MAX_VIDEO_FRAMES', 100))
    
    # Analysis Configuration
    MIN_CONFIDENCE_SCORE = float(os.environ.get('MIN_CONFIDENCE_SCORE', 0.5))
    MAX_IMAGES_PER_URL = int(os.environ.get('MAX_IMAGES_PER_URL', 10))
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # CORS Configuration
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:5000').split(',')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_ECHO = False
    LOG_LEVEL = 'WARNING'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
