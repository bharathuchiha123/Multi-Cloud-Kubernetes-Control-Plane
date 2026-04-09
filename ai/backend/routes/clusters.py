"""
Cluster management routes for adding, listing, deleting, and health checking clusters.
"""

from flask import Blueprint, request, jsonify, current_app
from database.db import db
from database.models import Cluster
from services.kubernetes_service import KubernetesService
from utils.validators import Validators
from utils.logger import logger
import os
from datetime import datetime
from config import Config
from werkzeug.utils import secure_filename

clusters_bp = Blueprint('clusters', __name__)

@clusters_bp.route('/clusters', methods=['GET'])
def get_clusters():
    """Get all clusters."""
    try:
        clusters = Cluster.query.order_by(Cluster.created_at.desc()).all()
        return jsonify({
            'success': True,
            'clusters': [cluster.to_dict() for cluster in clusters],
            'total': len(clusters)
        }), 200
    except Exception as e:
        logger.error(f"Error getting clusters: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@clusters_bp.route('/clusters', methods=['POST'])
def add_cluster():
    """
    Add a new cluster with kubeconfig file upload.
    
    Form data:
    - name: Cluster name
    - provider: Cloud provider (gke, eks, aks)
    - kubeconfig: Kubeconfig file
    """
    try:
        # Validate required fields
        name = request.form.get('name', '').strip()
        provider = request.form.get('provider', '').strip()
        
        # Validate cluster name
        valid_name, name_msg = Validators.validate_cluster_name(name)
        if not valid_name:
            return jsonify({'success': False, 'message': name_msg}), 400
        
        # Validate provider
        valid_provider, provider_msg = Validators.validate_provider(provider)
        if not valid_provider:
            return jsonify({'success': False, 'message': provider_msg}), 400
        
        # Check if cluster already exists
        existing_cluster = Cluster.query.filter_by(name=name).first()
        if existing_cluster:
            return jsonify({'success': False, 'message': 'Cluster with this name already exists'}), 409
        
        # Handle kubeconfig file upload
        if 'kubeconfig' not in request.files:
            return jsonify({'success': False, 'message': 'Kubeconfig file is required'}), 400
        
        kubeconfig_file = request.files['kubeconfig']
        
        if kubeconfig_file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        # Validate file extension
        allowed_extensions = Config.ALLOWED_KUBECONFIG_EXTENSIONS
        if not Validators.allowed_file(kubeconfig_file.filename, allowed_extensions):
            return jsonify({
                'success': False,
                'message': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'
            }), 400
        
        # Save kubeconfig file
        filename = secure_filename(f"{name}_{kubeconfig_file.filename}")
        kubeconfig_path = os.path.join(Config.KUBECONFIG_FOLDER, filename)
        kubeconfig_file.save(kubeconfig_path)
        
        # Validate kubeconfig
        valid_kubeconfig, kubeconfig_msg = Validators.validate_kubeconfig(kubeconfig_path)
        if not valid_kubeconfig:
            # Remove invalid file
            os.remove(kubeconfig_path)
            return jsonify({'success': False, 'message': kubeconfig_msg}), 400
        
        # Create cluster in database
        cluster = Cluster(
            name=name,
            provider=provider.lower(),
            kubeconfig_path=kubeconfig_path,
            status='pending',
            node_count=0
        )
        
        db.session.add(cluster)
        db.session.commit()
        
        logger.info(f"Cluster added: {name} ({provider})")
        
        return jsonify({
            'success': True,
            'message': 'Cluster added successfully',
            'cluster': cluster.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error adding cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@clusters_bp.route('/clusters/<int:cluster_id>', methods=['DELETE'])
def delete_cluster(cluster_id):
    """Delete a cluster."""
    try:
        cluster = Cluster.query.get(cluster_id)
        
        if not cluster:
            return jsonify({'success': False, 'message': 'Cluster not found'}), 404
        
        # Delete kubeconfig file
        if os.path.exists(cluster.kubeconfig_path):
            os.remove(cluster.kubeconfig_path)
        
        # Delete from database
        cluster_name = cluster.name
        db.session.delete(cluster)
        db.session.commit()
        
        logger.info(f"Cluster deleted: {cluster_name}")
        
        return jsonify({
            'success': True,
            'message': f'Cluster "{cluster_name}" deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@clusters_bp.route('/clusters/<int:cluster_id>/health', methods=['GET'])
def check_cluster_health(cluster_id):
    """
    Check health of a specific cluster.
    Updates cluster status in database.
    """
    try:
        cluster = Cluster.query.get(cluster_id)
        
        if not cluster:
            return jsonify({'success': False, 'message': 'Cluster not found'}), 404
        
        # Check cluster health
        k8s_service = KubernetesService(kubeconfig_path=cluster.kubeconfig_path)
        health_info = k8s_service.check_health()
        
        # Update cluster in database
        cluster.status = health_info['status']
        cluster.node_count = health_info['nodes']
        cluster.cpu_usage = health_info.get('cpu_usage', 0.0)
        cluster.memory_usage = health_info.get('memory_usage', 0.0)
        cluster.last_sync = datetime.utcnow()
        
        db.session.commit()
        
        logger.info(f"Health check for cluster {cluster.name}: {health_info['status']}")
        
        return jsonify({
            'success': True,
            'cluster': cluster.to_dict(),
            'health': health_info
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking cluster health: {str(e)}")
        return jsonify({'success': False, 'message': f'Health check failed: {str(e)}'}), 500

@clusters_bp.route('/clusters/<int:cluster_id>', methods=['GET'])
def get_cluster(cluster_id):
    """Get a specific cluster by ID."""
    try:
        cluster = Cluster.query.get(cluster_id)
        
        if not cluster:
            return jsonify({'success': False, 'message': 'Cluster not found'}), 404
        
        return jsonify({
            'success': True,
            'cluster': cluster.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
