/**
 * Deployment Management Logic
 * Handles manifest deployment, rollback, and deployment history.
 */

// Load deployments
async function loadDeployments() {
    try {
        const response = await API.getDeployments();
        displayDeployments(response.deployments);
    } catch (error) {
        showToast('Failed to load deployments', 'error');
    }
}

// Display deployments in table
function displayDeployments(deployments) {
    const tbody = document.getElementById('deploymentsTableBody');
    
    if (!deployments || deployments.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No deployments yet. Click "Deploy Manifest" to get started.</td></tr>';
        return;
    }
    
    tbody.innerHTML = deployments.map(deployment => `
        <tr>
            <td><strong>${deployment.manifest_name}</strong></td>
            <td>${deployment.cluster_name}</td>
            <td><span class="status-badge ${getStatusBadgeClass(deployment.status)}">${deployment.status}</span></td>
            <td>${deployment.git_commit_id ? deployment.git_commit_id.substring(0, 8) : 'N/A'}</td>
            <td>${formatDate(deployment.deployed_at)}</td>
            <td>
                ${deployment.status !== 'rolled_back' ? `<button class="btn-secondary btn-small" onclick="rollbackDeployment(${deployment.id})">Rollback</button>` : '<span style="color: var(--text-secondary);">Rolled Back</span>'}
            </td>
        </tr>
    `).join('');
}

// Load clusters for dropdown
async function loadClustersForDropdown() {
    try {
        const response = await API.getClusters();
        const select = document.getElementById('deployCluster');
        
        if (!select) return;
        
        if (response.clusters.length === 0) {
            select.innerHTML = '<option value="">No clusters available - add a cluster first</option>';
            return;
        }
        
        select.innerHTML = '<option value="">Select cluster</option>' + 
            response.clusters.map(cluster => 
                `<option value="${cluster.id}">${cluster.name} (${cluster.provider.toUpperCase()})</option>`
            ).join('');
    } catch (error) {
        console.error('Error loading clusters:', error);
    }
}

// Initialize deployments page
document.addEventListener('DOMContentLoaded', () => {
    loadDeployments();
    loadClustersForDropdown();
    
    const deployBtn = document.getElementById('deployBtn');
    if (deployBtn) {
        deployBtn.addEventListener('click', () => {
            openModal('deployModal');
        });
    }
    
    const deployForm = document.getElementById('deployForm');
    if (deployForm) {
        deployForm.addEventListener('submit', handleDeploy);
    }
});

// Handle deployment
async function handleDeploy(e) {
    e.preventDefault();
    
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const errorDiv = document.getElementById('deployError');
    
    const originalText = showLoading(submitBtn);
    errorDiv.style.display = 'none';
    
    try {
        const data = {
            cluster_id: parseInt(form.cluster_id.value),
            manifest_name: form.manifest_name.value,
            manifest_content: form.manifest_content.value
        };
        
        const response = await API.deployManifest(data);
        
        if (response.success) {
            showToast('Deployment successful', 'success');
            closeModal('deployModal');
            form.reset();
            loadDeployments();
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';
        showToast('Deployment failed', 'error');
    } finally {
        hideLoading(submitBtn, originalText);
    }
}

// Rollback deployment
async function rollbackDeployment(deploymentId) {
    if (!confirm('Are you sure you want to rollback this deployment?')) {
        return;
    }
    
    try {
        showToast('Rolling back deployment...', 'info');
        const response = await API.rollbackDeployment(deploymentId);
        
        if (response.success) {
            showToast('Deployment rolled back successfully', 'success');
            loadDeployments();
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        showToast('Rollback failed: ' + error.message, 'error');
    }
}
