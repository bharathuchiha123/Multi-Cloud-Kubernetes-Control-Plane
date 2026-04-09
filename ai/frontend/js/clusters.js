/**
 * Cluster Management Logic
 * Handles cluster CRUD operations and health checks.
 */

// Load clusters
async function loadClusters() {
    try {
        const response = await API.getClusters();
        displayClusters(response.clusters);
    } catch (error) {
        showToast('Failed to load clusters', 'error');
    }
}

// Display clusters in table
function displayClusters(clusters) {
    const tbody = document.getElementById('clustersTableBody');
    
    if (!clusters || clusters.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No clusters connected. Click "Add Cluster" to get started.</td></tr>';
        return;
    }
    
    tbody.innerHTML = clusters.map(cluster => `
        <tr>
            <td><strong>${cluster.name}</strong></td>
            <td><span class="status-badge ${getProviderBadgeClass(cluster.provider)}">${cluster.provider.toUpperCase()}</span></td>
            <td><span class="status-badge ${getStatusBadgeClass(cluster.status)}">${cluster.status}</span></td>
            <td>${cluster.node_count}</td>
            <td>${formatDate(cluster.last_sync)}</td>
            <td>
                <button class="btn-secondary btn-small" onclick="checkHealth(${cluster.id})">Health Check</button>
                <button class="btn-secondary btn-small btn-danger" onclick="deleteCluster(${cluster.id}, '${cluster.name}')">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Add cluster form handler
document.addEventListener('DOMContentLoaded', () => {
    loadClusters();
    
    const addClusterBtn = document.getElementById('addClusterBtn');
    if (addClusterBtn) {
        addClusterBtn.addEventListener('click', () => {
            openModal('addClusterModal');
        });
    }
    
    const importGCPBtn = document.getElementById('importGCPBtn');
    if (importGCPBtn) {
        importGCPBtn.addEventListener('click', () => {
            openModal('gcpImportModal');
        });
    }
    
    const fetchGCPBtn = document.getElementById('fetchGCPBtn');
    if (fetchGCPBtn) {
        fetchGCPBtn.addEventListener('click', handleGCPImport);
    }
    
    const addClusterForm = document.getElementById('addClusterForm');
    if (addClusterForm) {
        addClusterForm.addEventListener('submit', handleAddCluster);
    }
});

// Handle add cluster
async function handleAddCluster(e) {
    e.preventDefault();
    
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const errorDiv = document.getElementById('clusterError');
    
    const originalText = showLoading(submitBtn);
    errorDiv.style.display = 'none';
    
    try {
        const formData = new FormData(form);
        
        const response = await API.addCluster(formData);
        
        if (response.success) {
            showToast('Cluster added successfully', 'success');
            closeModal('addClusterModal');
            form.reset();
            loadClusters();
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';
        showToast('Failed to add cluster', 'error');
    } finally {
        hideLoading(submitBtn, originalText);
    }
}

// Check cluster health
async function checkHealth(clusterId) {
    try {
        showToast('Checking cluster health...', 'info');
        const response = await API.checkClusterHealth(clusterId);
        
        if (response.success) {
            showToast(`Cluster is ${response.cluster.status}`, response.cluster.status === 'healthy' ? 'success' : 'error');
            loadClusters();
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        showToast('Health check failed: ' + error.message, 'error');
    }
}

// Delete cluster
async function deleteCluster(clusterId, clusterName) {
    if (!confirm(`Are you sure you want to delete cluster "${clusterName}"?`)) {
        return;
    }
    
    try {
        const response = await API.deleteCluster(clusterId);
        
        if (response.success) {
            showToast('Cluster deleted successfully', 'success');
            loadClusters();
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        showToast('Failed to delete cluster', 'error');
    }
}

// Handle GCP import
async function handleGCPImport() {
    const projectId = document.getElementById('gcpProjectId').value.trim();
    const location = document.getElementById('gcpLocation').value.trim() || '-';
    const fetchBtn = document.getElementById('fetchGCPBtn');
    const errorDiv = document.getElementById('gcpError');
    const clustersListDiv = document.getElementById('gcpClustersList');
    
    if (!projectId) {
        errorDiv.textContent = 'Project ID is required';
        errorDiv.style.display = 'block';
        return;
    }
    
    const originalText = showLoading(fetchBtn);
    errorDiv.style.display = 'none';
    clustersListDiv.innerHTML = '';
    
    try {
        const response = await API.getGKEClusters(projectId, location);
        
        if (response.success && response.clusters.length > 0) {
            displayGCPClusters(response.clusters, projectId, location);
            showToast(`Found ${response.total} GKE clusters`, 'success');
        } else {
            clustersListDiv.innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 20px;">No clusters found in this project</p>';
            showToast(response.message || 'No clusters found', 'info');
        }
    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';
        showToast('Failed to fetch GKE clusters', 'error');
    } finally {
        hideLoading(fetchBtn, originalText);
    }
}

// Display GCP clusters in modal
function displayGCPClusters(clusters, projectId, location) {
    const clustersListDiv = document.getElementById('gcpClustersList');
    
    const html = `
        <div style="margin-top: 20px;">
            <h3 style="margin-bottom: 16px; font-size: 18px;">Found ${clusters.length} GKE Cluster(s)</h3>
            <div style="display: grid; gap: 12px;">
                ${clusters.map(cluster => `
                    <div style="background: var(--bg-card); padding: 16px; border-radius: 8px; border: 2px solid var(--border-color);">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                            <div>
                                <h4 style="font-size: 16px; margin-bottom: 4px;">${cluster.name}</h4>
                                <p style="font-size: 13px; color: var(--text-secondary);">Location: ${cluster.location}</p>
                            </div>
                            <span class="status-badge ${getStatusBadgeClass(cluster.status)}">${cluster.status}</span>
                        </div>
                        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px; font-size: 13px;">
                            <div>
                                <span style="color: var(--text-secondary);">Nodes:</span>
                                <strong>${cluster.current_node_count}</strong>
                            </div>
                            <div>
                                <span style="color: var(--text-secondary);">CPU Usage:</span>
                                <strong>${cluster.cpu_usage}%</strong>
                            </div>
                            <div>
                                <span style="color: var(--text-secondary);">Memory:</span>
                                <strong>${cluster.memory_usage}%</strong>
                            </div>
                        </div>
                        <button class="btn-primary btn-small" onclick="importGKECluster('${projectId}', '${location}', '${cluster.name}')" style="width: 100%;">
                            Import to Control Plane
                        </button>
                    </div>
                `).join('')}
            </div>
        </div>
    `;
    
    clustersListDiv.innerHTML = html;
}

// Import GKE cluster to control plane
async function importGKECluster(projectId, location, clusterName) {
    try {
        showToast('Importing cluster...', 'info');
        
        const response = await API.importGKECluster({
            project_id: projectId,
            location: location,
            cluster_name: clusterName
        });
        
        if (response.success) {
            showToast('Cluster information retrieved! You can now add it manually with the kubeconfig.', 'success');
            closeModal('gcpImportModal');
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        showToast('Import failed: ' + error.message, 'error');
    }
}
