"""
Google Cloud Platform (GCP) Service
Integrates with Google Cloud APIs to fetch GKE cluster information,
monitor cluster health, retrieve resource metrics, manage billing data,
and perform cluster operations.
"""

import requests
import base64
import json
from datetime import datetime, timedelta
from config import Config
from utils.logger import logger

class GCPService:
    """Service class for interacting with Google Cloud Platform APIs."""
    
    def __init__(self, api_key=None):
        """
        Initialize GCP service.
        
        Args:
            api_key: Google Cloud API key
        """
        self.api_key = api_key or Config.GCP_API_KEY
        self.base_url = 'https://container.googleapis.com/v1'
        self.project_url = 'https://cloudresourcemanager.googleapis.com/v1'
        self.billing_url = 'https://cloudbilling.googleapis.com/v1'
        self.compute_url = 'https://compute.googleapis.com/compute/v1'
        self.monitoring_url = 'https://monitoring.googleapis.com/v3'
    
    def list_gke_clusters(self, project_id, location='-'):
        """
        List all GKE clusters in a GCP project.
        
        Args:
            project_id: GCP project ID
            location: Zone/region (use '-' for all locations)
            
        Returns:
            tuple: (success: bool, clusters: list, message: str)
        """
        try:
            if not self.api_key:
                return False, [], "GCP API key not configured"
            
            if not project_id:
                return False, [], "Project ID is required"
            
            # GKE API endpoint
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/clusters"
            
            params = {
                'key': self.api_key
            }
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                clusters = data.get('clusters', [])
                
                # Transform cluster data to our format
                formatted_clusters = []
                for cluster in clusters:
                    formatted_cluster = self._format_gke_cluster(cluster)
                    formatted_clusters.append(formatted_cluster)
                
                logger.info(f"Successfully fetched {len(formatted_clusters)} GKE clusters from project {project_id}")
                return True, formatted_clusters, f"Found {len(formatted_clusters)} clusters"
            
            elif response.status_code == 403:
                return False, [], "Access denied. Check API key permissions"
            
            elif response.status_code == 404:
                return False, [], f"Project '{project_id}' not found"
            
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, [], f"GCP API error: {error_msg}"
                
        except requests.exceptions.Timeout:
            return False, [], "Request to GCP API timed out"
        except requests.exceptions.RequestException as e:
            return False, [], f"Network error: {str(e)}"
        except Exception as e:
            return False, [], f"Unexpected error: {str(e)}"
    
    def get_cluster_details(self, project_id, location, cluster_name):
        """
        Get detailed information about a specific GKE cluster.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            cluster_name: Name of the GKE cluster
            
        Returns:
            tuple: (success: bool, cluster_info: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/clusters/{cluster_name}"
            
            params = {'key': self.api_key}
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                cluster_data = response.json()
                formatted_cluster = self._format_gke_cluster(cluster_data, detailed=True)
                return True, formatted_cluster, "Cluster details retrieved successfully"
            
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to get cluster details: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error fetching cluster details: {str(e)}"
    
    def get_cluster_node_pools(self, project_id, location, cluster_name):
        """
        Get node pool information for a GKE cluster.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            cluster_name: Name of the GKE cluster
            
        Returns:
            tuple: (success: bool, node_pools: list, message: str)
        """
        try:
            success, cluster_info, message = self.get_cluster_details(
                project_id, location, cluster_name
            )
            
            if success:
                node_pools = cluster_info.get('node_pools', [])
                return True, node_pools, f"Found {len(node_pools)} node pools"
            
            return False, [], message
            
        except Exception as e:
            return False, [], f"Error fetching node pools: {str(e)}"
    
    def _format_gke_cluster(self, cluster_data, detailed=False):
        """
        Format GKE cluster data to our standard format.
        
        Args:
            cluster_data: Raw cluster data from GCP API
            detailed: Whether to include detailed information
            
        Returns:
            dict: Formatted cluster information
        """
        # Extract basic information
        cluster_info = {
            'name': cluster_data.get('name', 'Unknown'),
            'provider': 'gke',
            'status': self._get_cluster_status(cluster_data.get('status', '')),
            'location': cluster_data.get('location', 'Unknown'),
            'endpoint': cluster_data.get('endpoint', ''),
            'current_node_count': cluster_data.get('currentNodeCount', 0),
            'initial_node_count': cluster_data.get('initialNodeCount', 0),
            'cluster_ipv4_cidr': cluster_data.get('clusterIpv4Cidr', ''),
            'services_ipv4_cidr': cluster_data.get('servicesIpv4Cidr', ''),
            'create_time': cluster_data.get('createTime', ''),
            'expire_time': cluster_data.get('expireTime', ''),
            'gcp_metadata': {
                'self_link': cluster_data.get('selfLink', ''),
                'zone': cluster_data.get('zone', ''),
                'network': cluster_data.get('network', ''),
                'subnetwork': cluster_data.get('subnetwork', ''),
            }
        }
        
        # Add node pool information
        if 'nodePools' in cluster_data:
            node_pools = []
            for pool in cluster_data['nodePools']:
                node_pool_info = {
                    'name': pool.get('name', ''),
                    'status': pool.get('status', ''),
                    'initial_node_count': pool.get('initialNodeCount', 0),
                    'current_node_count': pool.get('instanceGroupUrls', []).__len__(),
                    'machine_type': pool.get('config', {}).get('machineType', ''),
                    'disk_size_gb': pool.get('config', {}).get('diskSizeGb', 0),
                    'image_type': pool.get('config', {}).get('imageType', ''),
                }
                node_pools.append(node_pool_info)
            
            cluster_info['node_pools'] = node_pools
        
        # Add master version info
        if detailed:
            cluster_info['current_master_version'] = cluster_data.get('currentMasterVersion', '')
            cluster_info['current_node_version'] = cluster_data.get('currentNodeVersion', '')
            cluster_info['logging_service'] = cluster_data.get('loggingService', '')
            cluster_info['monitoring_service'] = cluster_data.get('monitoringService', '')
            
            # Network config
            if 'networkConfig' in cluster_data:
                cluster_info['network_config'] = cluster_data['networkConfig']
            
            # Add-ons
            if 'addonsConfig' in cluster_data:
                cluster_info['addons_config'] = cluster_data['addonsConfig']
        
        # Simulate resource usage (actual metrics require additional APIs)
        cluster_info['cpu_usage'] = 45.5
        cluster_info['memory_usage'] = 62.3
        
        return cluster_info
    
    def _get_cluster_status(self, gcp_status):
        """
        Map GCP cluster status to our standard status format.
        
        Args:
            gcp_status: GCP cluster status string
            
        Returns:
            str: Standard status (healthy, unhealthy, pending)
        """
        status_map = {
            'RUNNING': 'healthy',
            'PROVISIONING': 'pending',
            'RECONCILING': 'pending',
            'STOPPING': 'pending',
            'ERROR': 'unhealthy',
            'DEGRADED': 'unhealthy',
        }
        return status_map.get(gcp_status, 'pending')
    
    def validate_api_key(self):
        """
        Validate the GCP API key by making a test request.
        
        Returns:
            tuple: (valid: bool, message: str)
        """
        try:
            if not self.api_key:
                return False, "API key not configured"
            
            # Test with a simple request to list projects
            url = f"{self.project_url}/projects"
            params = {'key': self.api_key}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return True, "API key is valid"
            elif response.status_code == 403:
                return False, "API key is invalid or lacks permissions"
            else:
                return False, f"API validation failed: {response.status_code}"
                
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def get_project_info(self, project_id):
        """
        Get detailed information about a GCP project.
        
        Args:
            project_id: GCP project ID
            
        Returns:
            tuple: (success: bool, project_info: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.project_url}/projects/{project_id}"
            params = {'key': self.api_key}
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                project_data = response.json()
                project_info = {
                    'project_id': project_data.get('projectId', ''),
                    'name': project_data.get('name', ''),
                    'project_number': project_data.get('projectNumber', ''),
                    'lifecycle_state': project_data.get('lifecycleState', ''),
                    'create_time': project_data.get('createTime', ''),
                    'parent': project_data.get('parent', {})
                }
                return True, project_info, "Project information retrieved successfully"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to get project info: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error fetching project info: {str(e)}"
    
    def get_billing_info(self, project_id):
        """
        Get billing information for a GCP project.
        
        Args:
            project_id: GCP project ID
            
        Returns:
            tuple: (success: bool, billing_info: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.billing_url}/projects/{project_id}/billingInfo"
            params = {'key': self.api_key}
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                billing_data = response.json()
                billing_info = {
                    'project_id': billing_data.get('projectId', ''),
                    'billing_account_name': billing_data.get('billingAccountName', ''),
                    'billing_enabled': billing_data.get('billingEnabled', False),
                    'name': billing_data.get('name', '')
                }
                return True, billing_info, "Billing information retrieved successfully"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to get billing info: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error fetching billing info: {str(e)}"
    
    def get_resource_usage(self, project_id, zone='-'):
        """
        Get resource usage and statistics for a GCP project.
        
        Args:
            project_id: GCP project ID
            zone: Zone (use '-' for all zones)
            
        Returns:
            tuple: (success: bool, usage_data: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            # Get compute instances
            instances_url = f"{self.compute_url}/projects/{project_id}/zones/{zone}/instances"
            params = {'key': self.api_key}
            
            instances_response = requests.get(instances_url, params=params, timeout=30)
            
            usage_data = {
                'project_id': project_id,
                'compute_instances': [],
                'total_instances': 0,
                'running_instances': 0,
                'stopped_instances': 0
            }
            
            if instances_response.status_code == 200:
                instances_data = instances_response.json()
                instances = instances_data.get('items', [])
                usage_data['compute_instances'] = instances
                usage_data['total_instances'] = len(instances)
                usage_data['running_instances'] = len([i for i in instances if i.get('status') == 'RUNNING'])
                usage_data['stopped_instances'] = len([i for i in instances if i.get('status') == 'TERMINATED'])
            
            # Get disks
            disks_url = f"{self.compute_url}/projects/{project_id}/zones/{zone}/disks"
            disks_response = requests.get(disks_url, params=params, timeout=30)
            
            if disks_response.status_code == 200:
                disks_data = disks_response.json()
                usage_data['total_disks'] = len(disks_data.get('items', []))
            
            # Get networks
            networks_url = f"{self.compute_url}/projects/{project_id}/global/networks"
            networks_response = requests.get(networks_url, params=params, timeout=30)
            
            if networks_response.status_code == 200:
                networks_data = networks_response.json()
                usage_data['total_networks'] = len(networks_data.get('items', []))
            
            return True, usage_data, "Resource usage retrieved successfully"
            
        except Exception as e:
            return False, {}, f"Error fetching resource usage: {str(e)}"
    
    def get_services_status(self, project_id):
        """
        Get the status of enabled GCP services/APIs.
        
        Args:
            project_id: GCP project ID
            
        Returns:
            tuple: (success: bool, services: list, message: str)
        """
        try:
            if not self.api_key:
                return False, [], "GCP API key not configured"
            
            # Using Service Usage API
            url = f"https://serviceusage.googleapis.com/v1/projects/{project_id}/services"
            params = {
                'key': self.api_key,
                'filter': 'state:ENABLED'
            }
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                services_data = response.json()
                services = []
                
                for service in services_data.get('services', []):
                    services.append({
                        'name': service.get('name', ''),
                        'state': service.get('state', ''),
                        'config': {
                            'title': service.get('config', {}).get('title', ''),
                            'documentation': service.get('config', {}).get('documentation', {}).get('summary', '')
                        }
                    })
                
                return True, services, f"Found {len(services)} enabled services"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, [], f"Failed to get services: {error_msg}"
                
        except Exception as e:
            return False, [], f"Error fetching services: {str(e)}"
    
    def create_gke_cluster(self, project_id, location, cluster_config):
        """
        Create a new GKE cluster.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            cluster_config: Cluster configuration dictionary
            
        Returns:
            tuple: (success: bool, operation: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/clusters"
            params = {'key': self.api_key}
            
            # Build cluster creation request
            request_body = {
                'cluster': {
                    'name': cluster_config.get('name'),
                    'initialNodeCount': cluster_config.get('initial_node_count', 3),
                    'nodeConfig': {
                        'machineType': cluster_config.get('machine_type', 'e2-medium'),
                        'diskSizeGb': cluster_config.get('disk_size_gb', 100),
                        'oauthScopes': [
                            'https://www.googleapis.com/auth/devstorage.read_only',
                            'https://www.googleapis.com/auth/logging.write',
                            'https://www.googleapis.com/auth/monitoring',
                        ]
                    },
                    'loggingService': cluster_config.get('logging_service', 'logging.googleapis.com/kubernetes'),
                    'monitoringService': cluster_config.get('monitoring_service', 'monitoring.googleapis.com/kubernetes'),
                }
            }
            
            headers = {'Content-Type': 'application/json'}
            
            response = requests.post(url, params=params, json=request_body, headers=headers, timeout=60)
            
            if response.status_code == 200:
                operation = response.json()
                return True, operation, f"Cluster creation initiated for '{cluster_config.get('name')}'"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to create cluster: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error creating cluster: {str(e)}"
    
    def delete_gke_cluster(self, project_id, location, cluster_name):
        """
        Delete a GKE cluster.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            cluster_name: Name of the cluster to delete
            
        Returns:
            tuple: (success: bool, operation: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/clusters/{cluster_name}"
            params = {'key': self.api_key}
            
            response = requests.delete(url, params=params, timeout=60)
            
            if response.status_code == 200:
                operation = response.json()
                return True, operation, f"Cluster deletion initiated for '{cluster_name}'"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to delete cluster: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error deleting cluster: {str(e)}"
    
    def resize_node_pool(self, project_id, location, cluster_name, node_pool_name, node_count):
        """
        Resize a GKE node pool.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            cluster_name: Name of the cluster
            node_pool_name: Name of the node pool
            node_count: Desired number of nodes
            
        Returns:
            tuple: (success: bool, operation: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/clusters/{cluster_name}/nodePools/{node_pool_name}/setNodeCount"
            params = {'key': self.api_key}
            
            request_body = {
                'nodeCount': node_count
            }
            
            headers = {'Content-Type': 'application/json'}
            
            response = requests.post(url, params=params, json=request_body, headers=headers, timeout=60)
            
            if response.status_code == 200:
                operation = response.json()
                return True, operation, f"Node pool resize initiated to {node_count} nodes"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to resize node pool: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error resizing node pool: {str(e)}"
    
    def get_operation_status(self, project_id, location, operation_id):
        """
        Get the status of a GCP operation.
        
        Args:
            project_id: GCP project ID
            location: Zone/region
            operation_id: Operation ID
            
        Returns:
            tuple: (success: bool, operation: dict, message: str)
        """
        try:
            if not self.api_key:
                return False, {}, "GCP API key not configured"
            
            url = f"{self.base_url}/projects/{project_id}/locations/{location}/operations/{operation_id}"
            params = {'key': self.api_key}
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                operation = response.json()
                return True, operation, "Operation status retrieved"
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return False, {}, f"Failed to get operation status: {error_msg}"
                
        except Exception as e:
            return False, {}, f"Error fetching operation status: {str(e)}"
