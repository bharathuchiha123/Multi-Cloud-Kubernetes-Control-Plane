"""
GCP (Google Cloud Platform) routes for fetching GKE cluster information.
"""

from flask import Blueprint, request, jsonify
from services.gcp_service import GCPService
from utils.logger import logger
from config import Config

gcp_bp = Blueprint('gcp', __name__)

@gcp_bp.route('/gcp/clusters', methods=['GET'])
def list_gke_clusters():
    """
    List all GKE clusters from a GCP project.
    
    Query parameters:
    - project_id: GCP project ID (required)
    - location: Zone/region (optional, default: '-' for all)
    """
    try:
        project_id = request.args.get('project_id', Config.GCP_PROJECT_ID)
        location = request.args.get('location', '-')
        
        if not project_id:
            return jsonify({
                'success': False,
                'message': 'Project ID is required. Provide it as a query parameter or set GCP_PROJECT_ID in config.'
            }), 400
        
        gcp_service = GCPService()
        success, clusters, message = gcp_service.list_gke_clusters(project_id, location)
        
        if success:
            return jsonify({
                'success': True,
                'clusters': clusters,
                'total': len(clusters),
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error listing GKE clusters: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/cluster/details', methods=['GET'])
def get_cluster_details():
    """
    Get detailed information about a specific GKE cluster.
    
    Query parameters:
    - project_id: GCP project ID (required)
    - location: Zone/region (required)
    - cluster_name: Name of the cluster (required)
    """
    try:
        project_id = request.args.get('project_id')
        location = request.args.get('location')
        cluster_name = request.args.get('cluster_name')
        
        if not all([project_id, location, cluster_name]):
            return jsonify({
                'success': False,
                'message': 'Project ID, location, and cluster_name are required'
            }), 400
        
        gcp_service = GCPService()
        success, cluster_info, message = gcp_service.get_cluster_details(
            project_id, location, cluster_name
        )
        
        if success:
            return jsonify({
                'success': True,
                'cluster': cluster_info,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting cluster details: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/cluster/node-pools', methods=['GET'])
def get_cluster_node_pools():
    """
    Get node pool information for a GKE cluster.
    
    Query parameters:
    - project_id: GCP project ID (required)
    - location: Zone/region (required)
    - cluster_name: Name of the cluster (required)
    """
    try:
        project_id = request.args.get('project_id')
        location = request.args.get('location')
        cluster_name = request.args.get('cluster_name')
        
        if not all([project_id, location, cluster_name]):
            return jsonify({
                'success': False,
                'message': 'Project ID, location, and cluster_name are required'
            }), 400
        
        gcp_service = GCPService()
        success, node_pools, message = gcp_service.get_cluster_node_pools(
            project_id, location, cluster_name
        )
        
        if success:
            return jsonify({
                'success': True,
                'node_pools': node_pools,
                'total': len(node_pools),
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting node pools: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/validate-key', methods=['GET'])
def validate_api_key():
    """
    Validate the GCP API key.
    """
    try:
        gcp_service = GCPService()
        valid, message = gcp_service.validate_api_key()
        
        return jsonify({
            'success': valid,
            'message': message
        }), 200 if valid else 400
            
    except Exception as e:
        logger.error(f"Error validating API key: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/import-cluster', methods=['POST'])
def import_gke_cluster():
    """
    Import a GKE cluster from GCP into the control plane.
    
    Request body:
    {
        "project_id": "my-gcp-project",
        "location": "us-central1-a",
        "cluster_name": "my-cluster"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        project_id = data.get('project_id')
        location = data.get('location')
        cluster_name = data.get('cluster_name')
        
        if not all([project_id, location, cluster_name]):
            return jsonify({
                'success': False,
                'message': 'Project ID, location, and cluster_name are required'
            }), 400
        
        # Get cluster details from GCP
        gcp_service = GCPService()
        success, cluster_info, message = gcp_service.get_cluster_details(
            project_id, location, cluster_name
        )
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        # Return cluster information for import
        return jsonify({
            'success': True,
            'cluster': cluster_info,
            'message': f"Cluster '{cluster_name}' information retrieved successfully. You can now add it to the control plane."
        }), 200
            
    except Exception as e:
        logger.error(f"Error importing GKE cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/project/info', methods=['GET'])
def get_project_info():
    """
    Get information about a GCP project.
    
    Query parameters:
    - project_id: GCP project ID (required)
    """
    try:
        project_id = request.args.get('project_id')
        
        if not project_id:
            return jsonify({
                'success': False,
                'message': 'Project ID is required'
            }), 400
        
        gcp_service = GCPService()
        success, project_info, message = gcp_service.get_project_info(project_id)
        
        if success:
            return jsonify({
                'success': True,
                'project': project_info,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting project info: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/billing', methods=['GET'])
def get_billing_info():
    """
    Get billing information for a GCP project.
    
    Query parameters:
    - project_id: GCP project ID (required)
    """
    try:
        project_id = request.args.get('project_id')
        
        if not project_id:
            return jsonify({
                'success': False,
                'message': 'Project ID is required'
            }), 400
        
        gcp_service = GCPService()
        success, billing_info, message = gcp_service.get_billing_info(project_id)
        
        if success:
            return jsonify({
                'success': True,
                'billing': billing_info,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting billing info: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/resources/usage', methods=['GET'])
def get_resource_usage():
    """
    Get resource usage statistics for a GCP project.
    
    Query parameters:
    - project_id: GCP project ID (required)
    - zone: Zone (optional, default: '-')
    """
    try:
        project_id = request.args.get('project_id')
        zone = request.args.get('zone', '-')
        
        if not project_id:
            return jsonify({
                'success': False,
                'message': 'Project ID is required'
            }), 400
        
        gcp_service = GCPService()
        success, usage_data, message = gcp_service.get_resource_usage(project_id, zone)
        
        if success:
            return jsonify({
                'success': True,
                'usage': usage_data,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting resource usage: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/services', methods=['GET'])
def get_services_status():
    """
    Get enabled GCP services for a project.
    
    Query parameters:
    - project_id: GCP project ID (required)
    """
    try:
        project_id = request.args.get('project_id')
        
        if not project_id:
            return jsonify({
                'success': False,
                'message': 'Project ID is required'
            }), 400
        
        gcp_service = GCPService()
        success, services, message = gcp_service.get_services_status(project_id)
        
        if success:
            return jsonify({
                'success': True,
                'services': services,
                'total': len(services),
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting services: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/cluster/create', methods=['POST'])
def create_gke_cluster():
    """
    Create a new GKE cluster.
    
    Request body:
    {
        "project_id": "my-gcp-project",
        "location": "us-central1-a",
        "name": "new-cluster",
        "initial_node_count": 3,
        "machine_type": "e2-medium",
        "disk_size_gb": 100
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        project_id = data.get('project_id')
        location = data.get('location')
        
        if not all([project_id, location]):
            return jsonify({
                'success': False,
                'message': 'Project ID and location are required'
            }), 400
        
        gcp_service = GCPService()
        success, operation, message = gcp_service.create_gke_cluster(project_id, location, data)
        
        if success:
            return jsonify({
                'success': True,
                'operation': operation,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error creating GKE cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/cluster/delete', methods=['POST'])
def delete_gke_cluster():
    """
    Delete a GKE cluster.
    
    Request body:
    {
        "project_id": "my-gcp-project",
        "location": "us-central1-a",
        "cluster_name": "cluster-to-delete"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        project_id = data.get('project_id')
        location = data.get('location')
        cluster_name = data.get('cluster_name')
        
        if not all([project_id, location, cluster_name]):
            return jsonify({
                'success': False,
                'message': 'Project ID, location, and cluster_name are required'
            }), 400
        
        gcp_service = GCPService()
        success, operation, message = gcp_service.delete_gke_cluster(project_id, location, cluster_name)
        
        if success:
            return jsonify({
                'success': True,
                'operation': operation,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error deleting GKE cluster: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/cluster/resize', methods=['POST'])
def resize_node_pool():
    """
    Resize a GKE node pool.
    
    Request body:
    {
        "project_id": "my-gcp-project",
        "location": "us-central1-a",
        "cluster_name": "my-cluster",
        "node_pool_name": "default-pool",
        "node_count": 5
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 400
        
        project_id = data.get('project_id')
        location = data.get('location')
        cluster_name = data.get('cluster_name')
        node_pool_name = data.get('node_pool_name')
        node_count = data.get('node_count')
        
        if not all([project_id, location, cluster_name, node_pool_name, node_count]):
            return jsonify({
                'success': False,
                'message': 'All fields are required: project_id, location, cluster_name, node_pool_name, node_count'
            }), 400
        
        gcp_service = GCPService()
        success, operation, message = gcp_service.resize_node_pool(
            project_id, location, cluster_name, node_pool_name, node_count
        )
        
        if success:
            return jsonify({
                'success': True,
                'operation': operation,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error resizing node pool: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@gcp_bp.route('/gcp/operation/status', methods=['GET'])
def get_operation_status():
    """
    Get the status of a GCP operation.
    
    Query parameters:
    - project_id: GCP project ID (required)
    - location: Zone/region (required)
    - operation_id: Operation ID (required)
    """
    try:
        project_id = request.args.get('project_id')
        location = request.args.get('location')
        operation_id = request.args.get('operation_id')
        
        if not all([project_id, location, operation_id]):
            return jsonify({
                'success': False,
                'message': 'Project ID, location, and operation_id are required'
            }), 400
        
        gcp_service = GCPService()
        success, operation, message = gcp_service.get_operation_status(project_id, location, operation_id)
        
        if success:
            return jsonify({
                'success': True,
                'operation': operation,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting operation status: {str(e)}")
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
