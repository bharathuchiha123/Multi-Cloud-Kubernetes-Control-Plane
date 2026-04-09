"""
Manifest parser utility for parsing and validating Kubernetes YAML manifests.
Supports multi-document YAML files.
"""

import yaml

class ManifestParser:
    """Utility class for parsing Kubernetes manifests."""
    
    @staticmethod
    def parse_manifest(yaml_content):
        """
        Parse a YAML manifest content.
        
        Args:
            yaml_content: YAML string
            
        Returns:
            tuple: (success: bool, documents: list, error: str)
        """
        try:
            # Parse all YAML documents
            documents = list(yaml.safe_load_all(yaml_content))
            
            # Filter out empty documents
            documents = [doc for doc in documents if doc is not None]
            
            if not documents:
                return False, [], "No valid YAML documents found"
            
            return True, documents, None
            
        except yaml.YAMLError as e:
            return False, [], f"YAML parsing error: {str(e)}"
        except Exception as e:
            return False, [], f"Unexpected error: {str(e)}"
    
    @staticmethod
    def validate_manifest(yaml_content):
        """
        Validate a Kubernetes manifest.
        
        Args:
            yaml_content: YAML string
            
        Returns:
            dict: Validation result with status, resources, and errors
        """
        success, documents, error = ManifestParser.parse_manifest(yaml_content)
        
        if not success:
            return {
                'valid': False,
                'error': error,
                'resources': []
            }
        
        resources = []
        validation_errors = []
        
        for i, doc in enumerate(documents):
            # Check required fields
            if 'apiVersion' not in doc:
                validation_errors.append(f"Document {i+1}: Missing 'apiVersion'")
                continue
            
            if 'kind' not in doc:
                validation_errors.append(f"Document {i+1}: Missing 'kind'")
                continue
            
            if 'metadata' not in doc:
                validation_errors.append(f"Document {i+1}: Missing 'metadata'")
                continue
            
            if 'name' not in doc.get('metadata', {}):
                validation_errors.append(f"Document {i+1}: Missing metadata.name")
                continue
            
            # Extract resource information
            resource = {
                'apiVersion': doc['apiVersion'],
                'kind': doc['kind'],
                'name': doc['metadata']['name'],
                'namespace': doc['metadata'].get('namespace', 'default')
            }
            
            resources.append(resource)
        
        return {
            'valid': len(validation_errors) == 0,
            'errors': validation_errors,
            'resources': resources,
            'resource_count': len(resources)
        }
    
    @staticmethod
    def extract_resource_types(yaml_content):
        """
        Extract all resource types from a manifest.
        
        Args:
            yaml_content: YAML string
            
        Returns:
            list: List of resource type strings
        """
        success, documents, error = ManifestParser.parse_manifest(yaml_content)
        
        if not success:
            return []
        
        resource_types = []
        for doc in documents:
            if doc and 'kind' in doc:
                resource_types.append(doc['kind'])
        
        return resource_types
    
    @staticmethod
    def get_manifest_summary(yaml_content):
        """
        Get a summary of the manifest.
        
        Args:
            yaml_content: YAML string
            
        Returns:
            dict: Manifest summary
        """
        validation = ManifestParser.validate_manifest(yaml_content)
        
        if not validation['valid']:
            return {
                'valid': False,
                'error': validation.get('error', validation.get('errors', []))
            }
        
        # Count resource types
        resource_counts = {}
        for resource in validation['resources']:
            kind = resource['kind']
            resource_counts[kind] = resource_counts.get(kind, 0) + 1
        
        return {
            'valid': True,
            'total_resources': len(validation['resources']),
            'resource_types': resource_counts,
            'resources': validation['resources']
        }
