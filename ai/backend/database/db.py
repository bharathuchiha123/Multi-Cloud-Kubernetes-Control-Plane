"""
Database initialization and session management for the Multi-Cloud Kubernetes Control Plane.
Uses SQLAlchemy with SQLite for the MVP.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Initialize SQLAlchemy instance
db = SQLAlchemy()

def init_db(app):
    """
    Initialize the database with the Flask app.
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    with app.app_context():
        # Import models to ensure they are registered
        from database.models import User, Cluster, Deployment
        
        # Create all tables
        db.create_all()
        
        # Create default admin user if not exists
        create_default_admin()

def create_default_admin():
    """Create a default admin user for initial access."""
    from database.models import User
    import bcrypt
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        # Hash the default password
        hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
        
        admin = User(
            username='admin',
            password=hashed_password.decode('utf-8'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Default admin user created successfully")
