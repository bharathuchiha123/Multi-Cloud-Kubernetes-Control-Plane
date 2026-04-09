"""
Main Flask application entry point for the Multi-Cloud Kubernetes Control Plane.
Initializes the app, registers blueprints, and configures middleware.
"""

import os
import sys
from flask import Flask, jsonify
from flask_cors import CORS
from config import config, Config
from database.db import init_db

# Add backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_app(config_name=None):
    """
    Application factory function.
    
    Args:
        config_name: Configuration environment name
        
    Returns:
        Flask app instance
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    # Initialize Flask app
    app = Flask(__name__, 
                static_folder='../frontend',
                static_url_path='')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    CORS(app, supports_credentials=True)
    
    # Create necessary directories
    Config.init_app()
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.clusters import clusters_bp
    from routes.deployments import deployments_bp
    from routes.gitops import gitops_bp
    from routes.gcp import gcp_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(clusters_bp, url_prefix='/api')
    app.register_blueprint(deployments_bp, url_prefix='/api')
    app.register_blueprint(gitops_bp, url_prefix='/api')
    app.register_blueprint(gcp_bp, url_prefix='/api')
    
    # Serve frontend files
    @app.route('/')
    def serve_login():
        """Serve the login page."""
        return app.send_static_file('index.html')
    
    @app.route('/dashboard')
    def serve_dashboard():
        """Serve the dashboard page."""
        return app.send_static_file('dashboard.html')
    
    @app.route('/clusters')
    def serve_clusters():
        """Serve the clusters page."""
        return app.send_static_file('clusters.html')
    
    @app.route('/deployments')
    def serve_deployments():
        """Serve the deployments page."""
        return app.send_static_file('deployments.html')
    
    @app.route('/settings')
    def serve_settings():
        """Serve the settings page."""
        return app.send_static_file('settings.html')
    
    @app.route('/gcp')
    def serve_gcp():
        """Serve the GCP console page."""
        return app.send_static_file('gcp.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({
            'success': False,
            'message': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        """Handle file too large errors."""
        return jsonify({
            'success': False,
            'message': 'File too large. Maximum size is 16MB'
        }), 413
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Application health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'service': 'Multi-Cloud Kubernetes Control Plane'
        }), 200
    
    return app

# Create app instance for direct execution
app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("Multi-Cloud Kubernetes Control Plane")
    print("=" * 60)
    print("Starting Flask development server...")
    print("Access the application at: http://localhost:5000")
    print("Default credentials: admin / admin123")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
