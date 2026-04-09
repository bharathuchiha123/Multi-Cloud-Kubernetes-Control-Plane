"""
Provider mapper service for abstracting cloud provider-specific configurations.
Automatically maps generic storage and networking settings to provider-specific values.
"""

import yaml
import copy

class ProviderMapper:
    """Maps generic Kubernetes configurations to cloud provider-specific values."""
    
    # Storage class mappings for different providers
    STORAGE_CLASS_MAP = {
        'standard': {
            'gke': 'standard-rwo',
            'eks': 'gp2',
            'aks': 'managed-premium'
        },
        'ssd': {
            'gke': 'premium-rwo',
            'eks': 'io1',
            'aks': 'ultra'
        },
        'archive': {
            'gke': 'standard-rwo',
            'eks': 'sc1',
            'aks': 'cool'
        }
    }
    
    # Load balancer mappings for different providers
    LOAD_BALANCER_MAP = {
        'LoadBalancer': {
            'gke': 'gce',
            'eks': 'alb',
            'aks': 'azure-lb'
        },
        'Internal': {
            'gke': 'gce-internal',
            'eks': 'internal-alb',
            'aks': 'azure-internal-lb'
        }
    }
    
    # Ingress controller mappings
    INGRESS_MAP = {
        'nginx': {
            'gke': 'gce',
            'eks': 'alb',
            'aks': 'app-gateway'
        }
    }
    
    # Network policy mappings
    NETWORK_POLICY_MAP = {
        'calico': {
            'gke': 'calico',
            'eks': 'calico',
            'aks': 'azure'
        }
    }
    
    @staticmethod
    def get_storage_class(generic_class, provider):
        """
        Get provider-specific storage class name.
        
        Args:
            generic_class: Generic storage class name (e.g., 'standard')
            provider: Cloud provider (gke, eks, aks)
            
        Returns:
            str: Provider-specific storage class name
        """
        provider = provider.lower()
        if generic_class in ProviderMapper.STORAGE_CLASS_MAP:
            return ProviderMapper.STORAGE_CLASS_MAP[generic_class].get(provider, generic_class)
        return generic_class
    
    @staticmethod
    def get_load_balancer_type(lb_type, provider):
        """
        Get provider-specific load balancer type.
        
        Args:
            lb_type: Generic load balancer type
            provider: Cloud provider (gke, eks, aks)
            
        Returns:
            str: Provider-specific load balancer type
        """
        provider = provider.lower()
        if lb_type in ProviderMapper.LOAD_BALANCER_MAP:
            return ProviderMapper.LOAD_BALANCER_MAP[lb_type].get(provider, lb_type)
        return lb_type
    
    @staticmethod
    def map_manifest(manifest_yaml, provider):
        """
        Transform a generic Kubernetes manifest to provider-specific configuration.
        
        Args:
            manifest_yaml: YAML string of the Kubernetes manifest
            provider: Cloud provider (gke, eks, aks)
            
        Returns:
            str: Transformed YAML string with provider-specific values
        """
        try:
            # Parse YAML documents
            documents = list(yaml.safe_load_all(manifest_yaml))
            transformed_docs = []
            
            for doc in documents:
                if not doc:
                    continue
                
                transformed_doc = copy.deepcopy(doc)
                kind = doc.get('kind', '').lower()
                
                # Transform based on resource kind
                if kind == 'persistentvolumeclaim':
                    transformed_doc = ProviderMapper._transform_pvc(transformed_doc, provider)
                
                elif kind == 'service':
                    transformed_doc = ProviderMapper._transform_service(transformed_doc, provider)
                
                elif kind == 'ingress':
                    transformed_doc = ProviderMapper._transform_ingress(transformed_doc, provider)
                
                elif kind == 'storageclass':
                    transformed_doc = ProviderMapper._transform_storage_class(transformed_doc, provider)
                
                transformed_docs.append(transformed_doc)
            
            # Convert back to YAML
            return yaml.dump_all(transformed_docs, default_flow_style=False)
            
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML format: {str(e)}")
        except Exception as e:
            raise ValueError(f"Manifest transformation failed: {str(e)}")
    
    @staticmethod
    def _transform_pvc(pvc_doc, provider):
        """
        Transform PersistentVolumeClaim with provider-specific storage class.
        
        Args:
            pvc_doc: PVC dictionary
            provider: Cloud provider
            
        Returns:
            dict: Transformed PVC
        """
        spec = pvc_doc.get('spec', {})
        storage_class_name = spec.get('storageClassName', 'standard')
        
        # Map to provider-specific storage class
        mapped_class = ProviderMapper.get_storage_class(storage_class_name, provider)
        spec['storageClassName'] = mapped_class
        
        pvc_doc['spec'] = spec
        return pvc_doc
    
    @staticmethod
    def _transform_service(service_doc, provider):
        """
        Transform Service with provider-specific load balancer configuration.
        
        Args:
            service_doc: Service dictionary
            provider: Cloud provider
            
        Returns:
            dict: Transformed Service
        """
        spec = service_doc.get('spec', {})
        service_type = spec.get('type', 'ClusterIP')
        
        if service_type == 'LoadBalancer':
            # Add provider-specific annotations
            annotations = service_doc.get('metadata', {}).get('annotations', {})
            lb_type = ProviderMapper.get_load_balancer_type('LoadBalancer', provider)
            
            if provider == 'gke':
                annotations['cloud.google.com/load-balancer-type'] = lb_type
            elif provider == 'eks':
                annotations['kubernetes.io/ingress.class'] = 'alb'
                annotations['alb.ingress.kubernetes.io/scheme'] = 'internet-facing'
            elif provider == 'aks':
                annotations['service.beta.kubernetes.io/azure-load-balancer-type'] = lb_type
            
            if 'annotations' not in service_doc['metadata']:
                service_doc['metadata']['annotations'] = {}
            service_doc['metadata']['annotations'].update(annotations)
        
        return service_doc
    
    @staticmethod
    def _transform_ingress(ingress_doc, provider):
        """
        Transform Ingress with provider-specific configuration.
        
        Args:
            ingress_doc: Ingress dictionary
            provider: Cloud provider
            
        Returns:
            dict: Transformed Ingress
        """
        annotations = ingress_doc.get('metadata', {}).get('annotations', {})
        
        if provider == 'gke':
            annotations['kubernetes.io/ingress.class'] = 'gce'
        elif provider == 'eks':
            annotations['kubernetes.io/ingress.class'] = 'alb'
            annotations['alb.ingress.kubernetes.io/scheme'] = 'internet-facing'
        elif provider == 'aks':
            annotations['kubernetes.io/ingress.class'] = 'appgw'
        
        if 'annotations' not in ingress_doc['metadata']:
            ingress_doc['metadata']['annotations'] = {}
        ingress_doc['metadata']['annotations'].update(annotations)
        
        return ingress_doc
    
    @staticmethod
    def _transform_storage_class(sc_doc, provider):
        """
        Transform StorageClass with provider-specific provisioner.
        
        Args:
            sc_doc: StorageClass dictionary
            provider: Cloud provider
            
        Returns:
            dict: Transformed StorageClass
        """
        # Provider-specific provisioners
        provisioners = {
            'gke': 'kubernetes.io/gce-pd',
            'eks': 'ebs.csi.aws.com',
            'aks': 'disk.csi.azure.com'
        }
        
        sc_doc['provisioner'] = provisioners.get(provider, sc_doc.get('provisioner', 'default'))
        return sc_doc
