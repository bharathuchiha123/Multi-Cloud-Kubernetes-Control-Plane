"""
GitOps routes for managing Git operations, ArgoCD sync, and drift detection.
"""

from flask import Blueprint, request, jsonify
from services.git_service import GitService
from services.argocd_service import ArgoCDService
from utils.logger import logger

gitops_bp = Blueprint('gitops', __name__)

@gitops_bp.route('/gitops/status', methods=['GET'])
def get_gitops_status():
    """
    Get GitOps status including Git repository status and ArgoCD sync status.
    """
    try:
        # Get Git repository status
        git_service = GitService()
        git_status = git_service.get_repo_status()
        
        # Get ArgoCD sync status
        argocd_service = ArgoCDService()
        sync_status = argocd_service.get_sync_status()
        
        # Get commit history
        commit_history = git_service.get_commit_history(limit=5)
        
        return jsonify({
            'success': True,
            'git': git_status,
            'argocd': sync_status,
            'commit_history': commit_history
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting GitOps status: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gitops_bp.route('/gitops/sync', methods=['POST'])
def trigger_sync():
    """
    Trigger ArgoCD synchronization.
    
    Request body (optional):
    {
        "app_name": "web-app-production"
    }
    """
    try:
        data = request.get_json() or {}
        app_name = data.get('app_name', 'default-app')
        
        # Trigger ArgoCD sync
        argocd_service = ArgoCDService()
        sync_success, sync_message = argocd_service.sync_application(app_name)
        
        logger.info(f"ArgoCD sync triggered for {app_name}: {sync_message}")
        
        return jsonify({
            'success': sync_success,
            'message': sync_message,
            'app_name': app_name
        }), 200 if sync_success else 400
        
    except Exception as e:
        logger.error(f"Error triggering sync: {str(e)}")
        return jsonify({'success': False, 'message': f'Sync failed: {str(e)}'}), 500

@gitops_bp.route('/gitops/history', methods=['GET'])
def get_gitops_history():
    """
    Get GitOps deployment history with git commits.
    """
    try:
        limit = request.args.get('limit', 20, type=int)
        
        git_service = GitService()
        commits = git_service.get_commit_history(limit=limit)
        
        return jsonify({
            'success': True,
            'history': commits,
            'total': len(commits)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting GitOps history: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gitops_bp.route('/gitops/drift', methods=['GET'])
def check_drift():
    """
    Check for configuration drift between Git and cluster state.
    """
    try:
        app_name = request.args.get('app_name', 'default-app')
        
        argocd_service = ArgoCDService()
        drift_info = argocd_service.detect_drift(app_name)
        
        return jsonify({
            'success': True,
            'drift': drift_info
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking drift: {str(e)}")
        return jsonify({'success': False, 'message': f'Drift check failed: {str(e)}'}), 500

@gitops_bp.route('/gitops/applications', methods=['GET'])
def get_applications():
    """
    Get list of ArgoCD applications.
    """
    try:
        argocd_service = ArgoCDService()
        applications = argocd_service.get_applications_list()
        
        return jsonify({
            'success': True,
            'applications': applications,
            'total': len(applications)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting applications: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
