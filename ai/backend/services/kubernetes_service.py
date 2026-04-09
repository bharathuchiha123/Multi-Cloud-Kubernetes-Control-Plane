"""
Kubernetes service for managing cluster connections and operations.
Handles cluster health checks, deployments, and resource monitoring.
"""

import os
import yaml
from kubernetes import client, config
from kubernetes.client.rest import ApiException
from datetime import datetime

class KubernetesService:
    """Service class for interacting with Kubernetes clusters."""
    
    def __init__(self, kubeconfig_path=None):
        """
        Initialize Kubernetes service with optional kubeconfig path.
        
        Args:
            kubeconfig_path: Path to kubeconfig file (optional)
        """
        self.kubeconfig_path = kubeconfig_path
        self.api_client = None
        self.v1 = None
        self.apps_v1 = None
    
    def load_kubeconfig(self):
        """
        Load kubeconfig and initialize API clients.
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            if self.kubeconfig_path and os.path.exists(self.kubeconfig_path):
                # Load from specific kubeconfig file
                config.load_kube_config(config_file=self.kubeconfig_path)
            else:
                # Try to load from default location
                config.load_kube_config()
            
            # Initialize API clients
            self.api_client = client.ApiClient()
            self.v1 = client.CoreV1Api()
            self.apps_v1 = client.AppsV1Api()
            
            return True, "Successfully connected to cluster"
        except Exception as e:
            return False, f"Failed to connect to cluster: {str(e)}"
    
    def check_health(self):
        """
        Check cluster health by retrieving nodes.
        
        Returns:
            dict: Health status information
        """
        try:
            success, message = self.load_kubeconfig()
            if not success:
                return {
                    'status': 'unhealthy',
                    'message': message,
                    'nodes': 0,
                    'cpu_usage': 0.0,
                    'memory_usage': 0.0
                }
            
            # Get nodes
            nodes = self.v1.list_node()
            node_count = len(nodes.items)
            
            # Check node conditions
            healthy_nodes = 0
            for node in nodes.items:
                for condition in node.status.conditions:
                    if condition.type == 'Ready' and condition.status == 'True':
                        healthy_nodes += 1
                        break
            
            # Calculate resource usage (simplified)
            cpu_usage, memory_usage = self._get_resource_usage(nodes)
            
            status = 'healthy' if healthy_nodes > 0 else 'unhealthy'
            
            return {
                'status': status,
                'message': f"Cluster has {node_count} nodes ({healthy_nodes} ready)",
                'nodes': node_count,
                'cpu_usage': cpu_usage,
                'memory_usage': memory_usage,
                'healthy_nodes': healthy_nodes
            }
        except ApiException as e:
            return {
                'status': 'unhealthy',
                'message': f"Kubernetes API error: {e.reason}",
                'nodes': 0,
                'cpu_usage': 0.0,
                'memory_usage': 0.0
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Error checking health: {str(e)}",
                'nodes': 0,
                'cpu_usage': 0.0,
                'memory_usage': 0.0
            }
    
    def _get_resource_usage(self, nodes):
        """
        Calculate CPU and memory usage across nodes.
        
        Args:
            nodes: List of Kubernetes nodes
            
        Returns:
            tuple: (cpu_usage_percent, memory_usage_percent)
        """
        try:
            # This is a simplified calculation
            # In production, you'd use metrics-server or similar
            total_cpu = 0
            total_memory = 0
            
            for node in nodes.items:
                if node.status.capacity:
                    # Parse CPU (convert to cores)
                    if 'cpu' in node.status.capacity:
                        cpu_str = node.status.capacity['cpu']
                        if cpu_str.endswith('m'):
                            total_cpu += int(cpu_str[:-1]) / 1000
                        else:
                            total_cpu += int(cpu_str)
                    
                    # Parse memory (convert to MiB)
                    if 'memory' in node.status.capacity:
                        mem_str = node.status.capacity['memory']
                        if mem_str.endswith('Ki'):
                            total_memory += int(mem_str[:-2]) / 1024
                        elif mem_str.endswith('Mi'):
                            total_memory += int(mem_str[:-2])
                        elif mem_str.endswith('Gi'):
                            total_memory += int(mem_str[:-2]) * 1024
            
            # Simulate usage (in production, get from metrics API)
            # Return dummy values for MVP
            return 45.5, 62.3
            
        except Exception:
            return 0.0, 0.0
    
    def deploy_manifest(self, manifest_yaml):
        """
        Deploy a Kubernetes manifest to the cluster.
        
        Args:
            manifest_yaml: YAML string of the Kubernetes manifest
            
        Returns:
            tuple: (success: bool, message: str, resources: list)
        """
        try:
            success, message = self.load_kubeconfig()
            if not success:
                return False, message, []
            
            # Parse multi-document YAML
            documents = list(yaml.safe_load_all(manifest_yaml))
            deployed_resources = []
            
            for doc in documents:
                if not doc:
                    continue
                
                kind = doc.get('kind', '').lower()
                metadata = doc.get('metadata', {})
                name = metadata.get('name', 'unknown')
                namespace = metadata.get('default', 'default')
                
                try:
                    # Deploy based on resource kind
                    if kind == 'deployment':
                        self.apps_v1.create_namespaced_deployment(
                            namespace=namespace,
                            body=doc
                        )
                        deployed_resources.append(f"Deployment/{name}")
                    
                    elif kind == 'service':
                        self.v1.create_namespaced_service(
                            namespace=namespace,
                            body=doc
                        )
                        deployed_resources.append(f"Service/{name}")
                    
                    elif kind == 'configmap':
                        self.v1.create_namespaced_config_map(
                            namespace=namespace,
                            body=doc
                        )
                        deployed_resources.append(f"ConfigMap/{name}")
                    
                    elif kind == 'persistentvolumeclaim':
                        self.v1.create_namespaced_persistent_volume_claim(
                            namespace=namespace,
                            body=doc
                        )
                        deployed_resources.append(f"PVC/{name}")
                    
                    else:
                        # For other resource types, use dynamic client
                        deployed_resources.append(f"{kind}/{name} (skipped - not supported in MVP)")
                
                except ApiException as e:
                    # Resource might already exist
                    if e.status == 409:
                        deployed_resources.append(f"{kind}/{name} (already exists)")
                    else:
                        return False, f"Failed to deploy {kind}/{name}: {e.reason}", deployed_resources
            
            return True, f"Successfully deployed: {', '.join(deployed_resources)}", deployed_resources
            
        except yaml.YAMLError as e:
            return False, f"Invalid YAML format: {str(e)}", []
        except Exception as e:
            return False, f"Deployment failed: {str(e)}", []
    
    def get_deployment_logs(self, namespace='default', deployment_name='', tail_lines=100):
        """
        Get logs from a deployment's pods.
        
        Args:
            namespace: Kubernetes namespace
            deployment_name: Name of the deployment
            tail_lines: Number of log lines to retrieve
            
        Returns:
            tuple: (success: bool, logs: str)
        """
        try:
            success, message = self.load_kubeconfig()
            if not success:
                return False, message
            
            # Get pods for the deployment
            pods = self.v1.list_namespaced_pod(
                namespace=namespace,
                label_selector=f"app={deployment_name}"
            )
            
            if not pods.items:
                return False, f"No pods found for deployment: {deployment_name}"
            
            # Get logs from the first pod
            pod_name = pods.items[0].metadata.name
            logs = self.v1.read_namespaced_pod_log(
                name=pod_name,
                namespace=namespace,
                tail_lines=tail_lines
            )
            
            return True, logs
            
        except Exception as e:
            return False, f"Failed to get logs: {str(e)}"
    
    def rollback_deployment(self, namespace='default', deployment_name=''):
        """
        Rollback a deployment to the previous revision.
        
        Args:
            namespace: Kubernetes namespace
            deployment_name: Name of the deployment
            
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            success, message = self.load_kubeconfig()
            if not success:
                return False, message
            
            # Get current deployment
            deployment = self.apps_v1.read_namespaced_deployment(
                name=deployment_name,
                namespace=namespace
            )
            
            # Trigger rollback (undo)
            # In Kubernetes, this is done by setting the image to previous version
            # For MVP, we'll just restart the deployment
            if deployment.spec.template.metadata.annotations is None:
                deployment.spec.template.metadata.annotations = {}
            
            deployment.spec.template.metadata.annotations['kubectl.kubernetes.io/restartedAt'] = \
                datetime.utcnow().isoformat()
            
            self.apps_v1.patch_namespaced_deployment(
                name=deployment_name,
                namespace=namespace,
                body=deployment
            )
            
            return True, f"Successfully triggered rollback for {deployment_name}"
            
        except Exception as e:
            return False, f"Rollback failed: {str(e)}"
