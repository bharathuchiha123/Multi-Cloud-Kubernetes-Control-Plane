"""
SQLAlchemy database models for the Multi-Cloud Kubernetes Control Plane.
Defines User, Cluster, and Deployment models with relationships.
"""

from database.db import db
from datetime import datetime

class User(db.Model):
    """
    User model for authentication and authorization.
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at.isoformat()
        }

class Cluster(db.Model):
    """
    Cluster model for storing Kubernetes cluster information.
    Supports multiple cloud providers: GKE, EKS, AKS.
    """
    __tablename__ = 'clusters'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    provider = db.Column(db.String(20), nullable=False)  # GKE, EKS, AKS
    kubeconfig_path = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='pending', nullable=False)  # pending, healthy, unhealthy
    node_count = db.Column(db.Integer, default=0)
    cpu_usage = db.Column(db.Float, default=0.0)  # Percentage
    memory_usage = db.Column(db.Float, default=0.0)  # Percentage
    last_sync = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with deployments
    deployments = db.relationship('Deployment', backref='cluster', lazy=True)
    
    def to_dict(self):
        """Convert cluster object to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'provider': self.provider,
            'kubeconfig_path': self.kubeconfig_path,
            'status': self.status,
            'node_count': self.node_count,
            'cpu_usage': self.cpu_usage,
            'memory_usage': self.memory_usage,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'created_at': self.created_at.isoformat()
        }

class Deployment(db.Model):
    """
    Deployment model for tracking Kubernetes deployments.
    """
    __tablename__ = 'deployments'
    
    id = db.Column(db.Integer, primary_key=True)
    cluster_id = db.Column(db.Integer, db.ForeignKey('clusters.id'), nullable=False, index=True)
    manifest_name = db.Column(db.String(100), nullable=False)
    manifest_content = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending', nullable=False)  # pending, success, failed, rolled_back
    git_commit_id = db.Column(db.String(100), nullable=True)
    deployed_at = db.Column(db.DateTime, default=datetime.utcnow)
    logs = db.Column(db.Text, nullable=True)
    
    def to_dict(self):
        """Convert deployment object to dictionary."""
        return {
            'id': self.id,
            'cluster_id': self.cluster_id,
            'cluster_name': self.cluster.name if self.cluster else 'Unknown',
            'manifest_name': self.manifest_name,
            'status': self.status,
            'git_commit_id': self.git_commit_id,
            'deployed_at': self.deployed_at.isoformat() if self.deployed_at else None,
            'logs': self.logs
        }
