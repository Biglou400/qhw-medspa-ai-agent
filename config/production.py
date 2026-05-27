"""Production configuration for QHW MEDSPA AI Agent"""
import os

class ProductionConfig:
    """Production configuration settings"""
    
    # Flask settings
    DEBUG = False
    TESTING = False
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'CHANGE-THIS-IN-PRODUCTION-USE-STRONG-KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'CHANGE-THIS-JWT-KEY-IN-PRODUCTION')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///qhw_medspa_production.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_POOL_RECYCLE = 3600
    
    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Server
    HOST = '0.0.0.0'
    PORT = int(os.environ.get('PORT', 5000))
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', '/home/ubuntu/qhw_medspa_ai_agent/logs/production.log')
    
    # OpenAI (already set in environment)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    
    # GHL Integration
    GHL_API_KEY = os.environ.get('GHL_API_KEY', '')
    GHL_LOCATION_ID = os.environ.get('GHL_LOCATION_ID', 'sTlvBmkmprvkMvPdOFsT')

