"""
Deployment management routes for deploying manifests, viewing history, and rollbacks.
"""

from flask import Blueprint, request, jsonify
from database.db import db
from database.models import Cluster, Deployment
from services.kubernetes_service import KubernetesService
from services.provider_mapper import ProviderMapper
from services.git_service import GitService
from utils.manifest_parser import ManifestParser
from utils.validators import Validators
from utils.logger import logger
from datetime import datetime

deployments_bp = Blueprint('deployments', __name__)

@deployments_bp.route('/deployments', methods=['GET'])
def get_deployments():
    """Get all deployments with optional cluster filter."""
    try:
        cluster_id = request.args.get('cluster_id', type=int)
        
        query = Deployment.query.order_by(Deployment.deployed_at.desc())
        
        if cluster_id:
            query = query.filter_by(cluster_id=cluster_id)
        
        deployments = query.all()
        
        return jsonify({
            'success': True,
            'deployments': [deployment.to_dict() for deployment in deployments],
            'total': len(deployments)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting deployments: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@deployments_bp.route('/deployments', methods=['POST'])
def deploy_manifest():
    """
    Deploy a Kubernetes manifest to a selected cluster.
    
    Request body:
    {
        "cluster_id": 1,
        "manifest_name": "web-app",
        "manifest_content": "apiVersion: apps/v1\n..."
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        cluster_id = data.get('cluster_id')
        manifest_name = data.get('manifest_name', '').strip()
        manifest_content = data.get('manifest_content', '')
        
        # Validate inputs
        if not cluster_id:
            return jsonify({'success': False, 'message': 'Cluster ID is required'}), 400
        
        if not manifest_name:
            return jsonify({'success': False, 'message': 'Manifest name is required'}), 400
        
        if not manifest_content:
            return jsonify({'success': False, 'message': 'Manifest content is required'}), 400
        
        # Get cluster
        cluster = Cluster.query.get(cluster_id)
        if not cluster:
            return jsonify({'success': False, 'message': 'Cluster not found'}), 404
        
        # Validate manifest
        validation = ManifestParser.validate_manifest(manifest_content)
        if not validation['valid']:
            return jsonify({
                'success': False,
                'message': 'Invalid manifest',
                'errors': validation.get('errors', [])
            }), 400
        
        # Apply provider abstraction
        try:
            transformed_manifest = ProviderMapper.map_manifest(manifest_content, cluster.provider)
        except Exception as e:
            logger.warning(f"Provider mapping failed, using original manifest: {str(e)}")
            transformed_manifest = manifest_content
        
        # Save to Git repository
        git_service = GitService()
        git_success, git_message, commit_id = git_service.save_manifest(
            transformed_manifest,
            manifest_name,
            cluster.name
        )
        
        if not git_success:
            logger.warning(f"Git save failed: {git_message}")
            commit_id = None
        
        # Deploy to cluster
        k8s_service = KubernetesService(kubeconfig_path=cluster.kubeconfig_path)
        deploy_success, deploy_message, resources = k8s_service.deploy_manifest(transformed_manifest)
        
        # Create deployment record
        deployment = Deployment(
            cluster_id=cluster_id,
            manifest_name=manifest_name,
            manifest_content=transformed_manifest,
            status='success' if deploy_success else 'failed',
            git_commit_id=commit_id,
            deployed_at=datetime.utcnow(),
            logs=deploy_message
        )
        
        db.session.add(deployment)
        db.session.commit()
        
        logger.info(f"Deployment {manifest_name} to {cluster.name}: {'success' if deploy_success else 'failed'}")
        
        return jsonify({
            'success': deploy_success,
            'message': deploy_message,
            'deployment': deployment.to_dict(),
            'resources': resources,
            'git_commit': commit_id
        }), 201 if deploy_success else 400
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deploying manifest: {str(e)}")
        return jsonify({'success': False, 'message': f'Deployment failed: {str(e)}'}), 500

@deployments_bp.route('/deployments/<int:deployment_id>/rollback', methods=['POST'])
def rollback_deployment(deployment_id):
    """
    Rollback a deployment to previous version.
    """
    try:
        deployment = Deployment.query.get(deployment_id)
        
        if not deployment:
            return jsonify({'success': False, 'message': 'Deployment not found'}), 404
        
        # Get cluster
        cluster = Cluster.query.get(deployment.cluster_id)
        if not cluster:
            return jsonify({'success': False, 'message': 'Cluster not found'}), 404
        
        # Extract deployment name from manifest
        validation = ManifestParser.validate_manifest(deployment.manifest_content)
        if not validation['valid']:
            return jsonify({'success': False, 'message': 'Invalid manifest in deployment'}), 400
        
        # Find first Deployment resource
        deployment_name = None
        for resource in validation['resources']:
            if resource['kind'] == 'Deployment':
                deployment_name = resource['name']
                break
        
        if not deployment_name:
            return jsonify({
                'success': False,
                'message': 'No Deployment resource found in manifest to rollback'
            }), 400
        
        # Perform rollback
        k8s_service = KubernetesService(kubeconfig_path=cluster.kubeconfig_path)
        rollback_success, rollback_message = k8s_service.rollback_deployment(
            namespace='default',
            deployment_name=deployment_name
        )
        
        # Update deployment status
        if rollback_success:
            deployment.status = 'rolled_back'
            deployment.logs = f"Rolled back: {rollback_message}"
            db.session.commit()
        
        logger.info(f"Rollback for deployment {deployment_id}: {'success' if rollback_success else 'failed'}")
        
        return jsonify({
            'success': rollback_success,
            'message': rollback_message,
            'deployment': deployment.to_dict()
        }), 200 if rollback_success else 400
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error rolling back deployment: {str(e)}")
        return jsonify({'success': False, 'message': f'Rollback failed: {str(e)}'}), 500

@deployments_bp.route('/deployments/<int:deployment_id>', methods=['GET'])
def get_deployment(deployment_id):
    """Get a specific deployment by ID."""
    try:
        deployment = Deployment.query.get(deployment_id)
        
        if not deployment:
            return jsonify({'success': False, 'message': 'Deployment not found'}), 404
        
        return jsonify({
            'success': True,
            'deployment': deployment.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting deployment: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@deployments_bp.route('/deployments/validate', methods=['POST'])
def validate_manifest():
    """
    Validate a Kubernetes manifest without deploying.
    
    Request body:
    {
        "manifest_content": "apiVersion: apps/v1\n..."
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'manifest_content' not in data:
            return jsonify({'success': False, 'message': 'Manifest content is required'}), 400
        
        manifest_content = data['manifest_content']
        
        # Validate manifest
        validation = ManifestParser.validate_manifest(manifest_content)
        
        return jsonify({
            'success': validation['valid'],
            'validation': validation
        }), 200 if validation['valid'] else 400
        
    except Exception as e:
        logger.error(f"Error validating manifest: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
