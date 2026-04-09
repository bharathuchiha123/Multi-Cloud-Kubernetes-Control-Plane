/**
 * API Client for Multi-Cloud Kubernetes Control Plane
 * Handles all HTTP requests to the backend with error handling and authentication.
 */

const API = {
    baseURL: '',
    
    /**
     * Generic fetch wrapper with error handling
     */
    async request(endpoint, options = {}) {
        const url = this.baseURL + endpoint;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            credentials: 'same-origin',
            ...options
        };
        
        try {
            const response = await fetch(url, config);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.message || 'Request failed');
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    /**
     * GET request
     */
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },
    
    /**
     * POST request
     */
    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    /**
     * DELETE request
     */
    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    },
    
    /**
     * Upload file with form data
     */
    async upload(endpoint, formData) {
        const url = this.baseURL + endpoint;
        
        try {
            const response = await fetch(url, {
                method: 'POST',
                body: formData,
                credentials: 'same-origin'
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.message || 'Upload failed');
            }
            
            return data;
        } catch (error) {
            console.error('Upload Error:', error);
            throw error;
        }
    },
    
    /**
     * Check authentication status
     */
    async checkAuth() {
        try {
            const response = await this.get('/api/auth/session');
            return response.authenticated;
        } catch (error) {
            return false;
        }
    },
    
    /**
     * Login user
     */
    async login(username, password) {
        return this.post('/api/auth/login', { username, password });
    },
    
    /**
     * Logout user
     */
    async logout() {
        return this.post('/api/auth/logout');
    },
    
    /**
     * Get all clusters
     */
    async getClusters() {
        return this.get('/api/clusters');
    },
    
    /**
     * Add new cluster
     */
    async addCluster(formData) {
        return this.upload('/api/clusters', formData);
    },
    
    /**
     * Delete cluster
     */
    async deleteCluster(clusterId) {
        return this.delete(`/api/clusters/${clusterId}`);
    },
    
    /**
     * Check cluster health
     */
    async checkClusterHealth(clusterId) {
        return this.get(`/api/clusters/${clusterId}/health`);
    },
    
    /**
     * Get all deployments
     */
    async getDeployments() {
        return this.get('/api/deployments');
    },
    
    /**
     * Deploy manifest
     */
    async deployManifest(data) {
        return this.post('/api/deployments', data);
    },
    
    /**
     * Rollback deployment
     */
    async rollbackDeployment(deploymentId) {
        return this.post(`/api/deployments/${deploymentId}/rollback`);
    },
    
    /**
     * Validate manifest
     */
    async validateManifest(manifestContent) {
        return this.post('/api/deployments/validate', { manifestContent });
    },
    
    /**
     * Get GitOps status
     */
    async getGitOpsStatus() {
        return this.get('/api/gitops/status');
    },
    
    /**
     * Trigger GitOps sync
     */
    async triggerGitOpsSync(appName = 'default-app') {
        return this.post('/api/gitops/sync', { app_name: appName });
    },
    
    /**
     * Get GitOps history
     */
    async getGitOpsHistory(limit = 20) {
        return this.get(`/api/gitops/history?limit=${limit}`);
    },
    
    /**
     * Get GKE clusters from GCP
     */
    async getGKEClusters(projectId, location = '-') {
        return this.get(`/api/gcp/clusters?project_id=${projectId}&location=${location}`);
    },
    
    /**
     * Get GKE cluster details
     */
    async getGKEClusterDetails(projectId, location, clusterName) {
        return this.get(`/api/gcp/cluster/details?project_id=${projectId}&location=${location}&cluster_name=${clusterName}`);
    },
    
    /**
     * Import GKE cluster
     */
    async importGKECluster(data) {
        return this.post('/api/gcp/import-cluster', data);
    },
    
    /**
     * Validate GCP API key
     */
    async validateGCPKey() {
        return this.get('/api/gcp/validate-key');
    }
};
