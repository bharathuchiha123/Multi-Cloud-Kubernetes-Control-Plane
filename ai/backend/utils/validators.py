"""
Validators utility for validating inputs, kubeconfig files, and provider types.
"""

import os
import yaml
import re

class Validators:
    """Utility class for validating various inputs."""
    
    @staticmethod
    def validate_kubeconfig(file_path):
        """
        Validate a kubeconfig file.
        
        Args:
            file_path: Path to kubeconfig file
            
        Returns:
            tuple: (valid: bool, message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, "Kubeconfig file not found"
            
            # Check file size (max 1MB)
            file_size = os.path.getsize(file_path)
            if file_size > 1024 * 1024:
                return False, "Kubeconfig file too large (max 1MB)"
            
            # Try to parse YAML
            with open(file_path, 'r') as f:
                config = yaml.safe_load(f)
            
            if not config:
                return False, "Invalid kubeconfig: Empty file"
            
            # Check for required fields
            if 'clusters' not in config:
                return False, "Invalid kubeconfig: Missing 'clusters' section"
            
            if 'users' not in config:
                return False, "Invalid kubeconfig: Missing 'users' section"
            
            if 'contexts' not in config:
                return False, "Invalid kubeconfig: Missing 'contexts' section"
            
            # Validate at least one cluster is defined
            if len(config['clusters']) == 0:
                return False, "Invalid kubeconfig: No clusters defined"
            
            return True, "Valid kubeconfig file"
            
        except yaml.YAMLError as e:
            return False, f"Invalid YAML format: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    @staticmethod
    def validate_provider(provider):
        """
        Validate cloud provider type.
        
        Args:
            provider: Provider string
            
        Returns:
            tuple: (valid: bool, message: str)
        """
        valid_providers = ['gke', 'eks', 'aks']
        
        if not provider:
            return False, "Provider is required"
        
        if provider.lower() not in valid_providers:
            return False, f"Invalid provider: {provider}. Must be one of: {', '.join(valid_providers)}"
        
        return True, "Valid provider"
    
    @staticmethod
    def validate_cluster_name(name):
        """
        Validate cluster name.
        
        Args:
            name: Cluster name string
            
        Returns:
            tuple: (valid: bool, message: str)
        """
        if not name:
            return False, "Cluster name is required"
        
        if len(name) < 3:
            return False, "Cluster name must be at least 3 characters"
        
        if len(name) > 100:
            return False, "Cluster name must be less than 100 characters"
        
        # Check for valid characters (alphanumeric, hyphens, underscores)
        if not re.match(r'^[a-zA-Z0-9_-]+$', name):
            return False, "Cluster name can only contain letters, numbers, hyphens, and underscores"
        
        return True, "Valid cluster name"
    
    @staticmethod
    def validate_yaml_content(yaml_content):
        """
        Validate YAML content string.
        
        Args:
            yaml_content: YAML string
            
        Returns:
            tuple: (valid: bool, message: str, documents: list)
        """
        try:
            if not yaml_content or not yaml_content.strip():
                return False, "YAML content is empty", []
            
            # Try to parse
            documents = list(yaml.safe_load_all(yaml_content))
            documents = [doc for doc in documents if doc is not None]
            
            if not documents:
                return False, "No valid YAML documents found", []
            
            # Validate each document has required Kubernetes fields
            for i, doc in enumerate(documents):
                if 'apiVersion' not in doc:
                    return False, f"Document {i+1} missing 'apiVersion'", []
                if 'kind' not in doc:
                    return False, f"Document {i+1} missing 'kind'", []
                if 'metadata' not in doc:
                    return False, f"Document {i+1} missing 'metadata'", []
            
            return True, f"Valid YAML with {len(documents)} document(s)", documents
            
        except yaml.YAMLError as e:
            return False, f"Invalid YAML: {str(e)}", []
        except Exception as e:
            return False, f"Validation error: {str(e)}", []
    
    @staticmethod
    def validate_username(username):
        """
        Validate username.
        
        Args:
            username: Username string
            
        Returns:
            tuple: (valid: bool, message: str)
        """
        if not username:
            return False, "Username is required"
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(username) > 80:
            return False, "Username must be less than 80 characters"
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        return True, "Valid username"
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength.
        
        Args:
            password: Password string
            
        Returns:
            tuple: (valid: bool, message: str)
        """
        if not password:
            return False, "Password is required"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        return True, "Valid password"
    
    @staticmethod
    def allowed_file(filename, allowed_extensions):
        """
        Check if file has an allowed extension.
        
        Args:
            filename: Filename string
            allowed_extensions: Set of allowed extensions
            
        Returns:
            bool: True if allowed
        """
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
