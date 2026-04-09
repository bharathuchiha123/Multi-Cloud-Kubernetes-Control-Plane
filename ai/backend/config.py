"""
Configuration settings for the Multi-Cloud Kubernetes Control Plane.
Contains database URI, secret keys, upload paths, and other settings.
"""

import os
from datetime import timedelta

class Config:
    """Base configuration class with default settings."""
    
    # Flask secret key for session management
    # In production, use environment variable or secure key generation
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    
    # Database configuration - SQLite for MVP
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "k8s_control_plane.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_TYPE = 'filesystem'
    
    # File upload configuration
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    KUBECONFIG_FOLDER = os.path.join(UPLOAD_FOLDER, 'kubeconfigs')
    MANIFEST_FOLDER = os.path.join(UPLOAD_FOLDER, 'manifests')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_KUBECONFIG_EXTENSIONS = {'yaml', 'yml', 'conf', 'config'}
    
    # Git repository configuration
    GIT_REPO_PATH = os.path.join(BASE_DIR, 'git_repo')
    GIT_BRANCH = 'main'
    GIT_COMMIT_AUTHOR_NAME = 'K8s Control Plane'
    GIT_COMMIT_AUTHOR_EMAIL = 'control-plane@k8s.local'
    
    # ArgoCD configuration
    ARGOCD_SERVER_URL = os.environ.get('ARGOCD_SERVER_URL', 'http://localhost:8080')
    ARGOCD_USERNAME = os.environ.get('ARGOCD_USERNAME', 'admin')
    ARGOCD_PASSWORD = os.environ.get('ARGOCD_PASSWORD', 'admin')
    
    # Google Cloud Platform configuration
    GCP_API_KEY = os.environ.get('GCP_API_KEY', 'AIzaSyB9igvZ-nQt0F-5XwdSCc7zBgi5WOvCFe0')
    GCP_PROJECT_ID = os.environ.get('GCP_PROJECT_ID', '')
    
    # Logging configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.path.join(BASE_DIR, 'logs', 'app.log')
    
    # Create necessary directories
    @staticmethod
    def init_app():
        """Create necessary directories for uploads and logs."""
        os.makedirs(Config.KUBECONFIG_FOLDER, exist_ok=True)
        os.makedirs(Config.MANIFEST_FOLDER, exist_ok=True)
        os.makedirs(Config.GIT_REPO_PATH, exist_ok=True)
        os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)

class DevelopmentConfig(Config):
    """Development configuration with debug mode enabled."""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration with security settings."""
    DEBUG = False
    # In production, ensure SECRET_KEY is set via environment variable

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
