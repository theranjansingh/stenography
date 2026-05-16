# Configuration for development

import os

class Config:
    """Base configuration"""
    DEBUG = True
    TESTING = False
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    JSON_SORT_KEYS = False

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    ENV = 'development'
    JSON_SORT_KEYS = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    ENV = 'production'
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    UPLOAD_FOLDER = 'test_uploads'

# Select configuration based on environment
config_name = os.getenv('FLASK_ENV', 'development')
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}
config = config_map.get(config_name, DevelopmentConfig)
