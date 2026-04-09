/**
 * GCP Console Logic
 * Handles GCP project monitoring, resource management, and cluster operations.
 */

let currentProjectId = '';

// Initialize GCP Console
document.addEventListener('DOMContentLoaded', () => {
    setupTabs();
    setupEventListeners();
});

function setupEventListeners() {
    const loadProjectBtn = document.getElementById('loadProjectBtn');
    if (loadProjectBtn) {
        loadProjectBtn.addEventListener('click', loadGCPProject);
    }
    
    const refreshBtn = document.getElementById('refreshGCPBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => {
            if (currentProjectId) {
                loadGCPProject();
            }
        });
    }
}

// Setup tab navigation
function setupTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.dataset.tab;
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // Update panes
    document.querySelectorAll('.tab-pane').forEach(pane => {
        pane.classList.remove('active');
    });
    document.getElementById(`${tabName}-tab`).classList.add('active');
}

// Load GCP Project data
async function loadGCPProject() {
    const projectIdInput = document.getElementById('gcpProjectId');
    currentProjectId = projectIdInput.value.trim();
    
    if (!currentProjectId) {
        showToast('Please enter a GCP Project ID', 'error');
        return;
    }
    
    showToast('Loading GCP project data...', 'info');
    
    try {
        // Load all data in parallel
        const [clustersResponse, resourcesResponse, servicesResponse, billingResponse] = await Promise.allSettled([
            API.getGKEClusters(currentProjectId),
            API.get(`/api/gcp/resources/usage?project_id=${currentProjectId}`),
            API.get(`/api/gcp/services?project_id=${currentProjectId}`),
            API.get(`/api/gcp/billing?project_id=${currentProjectId}`)
        ]);
        
        // Update stats
        updateGCPStats(clustersResponse, resourcesResponse, servicesResponse, billingResponse);
        
        // Update tabs
        if (clustersResponse.status === 'fulfilled' && clustersResponse.value.success) {
            displayGKEClusters(clustersResponse.value.clusters);
        }
        
        if (resourcesResponse.status === 'fulfilled' && resourcesResponse.value.success) {
            displayResources(resourcesResponse.value.usage);
        }
        
        if (servicesResponse.status === 'fulfilled' && servicesResponse.value.success) {
            displayServices(servicesResponse.value.services);
        }
        
        if (billingResponse.status === 'fulfilled' && billingResponse.value.success) {
            displayBilling(billingResponse.value.billing);
        }
        
        // Show stats grid
        document.getElementById('gcpStatsGrid').style.display = 'grid';
        showToast('GCP project loaded successfully', 'success');
        
    } catch (error) {
        showToast('Failed to load GCP project: ' + error.message, 'error');
    }
}

// Update GCP statistics
function updateGCPStats(clustersRes, resourcesRes, servicesRes, billingRes) {
    // Clusters count
    if (clustersRes.status === 'fulfilled' && clustersRes.value.success) {
        document.getElementById('gcpClusterCount').textContent = clustersRes.value.total;
    }
    
    // Instances count
    if (resourcesRes.status === 'fulfilled' && resourcesRes.value.success) {
        document.getElementById('gcpInstanceCount').textContent = resourcesRes.value.usage.total_instances || 0;
    }
    
    // Services count
    if (servicesRes.status === 'fulfilled' && servicesRes.value.success) {
        document.getElementById('gcpServiceCount').textContent = servicesRes.value.total;
    }
    
    // Billing status
    if (billingRes.status === 'fulfilled' && billingRes.value.success) {
        const billingEnabled = billingRes.value.billing.billing_enabled;
        document.getElementById('gcpBillingStatus').textContent = billingEnabled ? 'Active' : 'Inactive';
    }
}

// Display GKE Clusters
function displayGKEClusters(clusters) {
    const container = document.getElementById('gcpClustersList');
    
    if (!clusters || clusters.length === 0) {
        container.innerHTML = '<p class="empty-state">No GKE clusters found in this project</p>';
        return;
    }
    
    container.innerHTML = `
        <div style="display: grid; gap: 16px;">
            ${clusters.map(cluster => `
                <div style="background: var(--bg-primary); padding: 20px; border-radius: 12px; border: 2px solid var(--border-color);">
                    <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 16px;">
                        <div>
                            <h4 style="font-size: 18px; margin-bottom: 4px;">${cluster.name}</h4>
                            <p style="font-size: 13px; color: var(--text-secondary);">📍 ${cluster.location}</p>
                        </div>
                        <span class="status-badge ${getStatusBadgeClass(cluster.status)}">${cluster.status}</span>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px;">
                        <div>
                            <span style="color: var(--text-secondary); font-size: 12px;">Nodes</span>
                            <p style="font-weight: 600;">${cluster.current_node_count}</p>
                        </div>
                        <div>
                            <span style="color: var(--text-secondary); font-size: 12px;">CPU Usage</span>
                            <p style="font-weight: 600;">${cluster.cpu_usage}%</p>
                        </div>
                        <div>
                            <span style="color: var(--text-secondary); font-size: 12px;">Memory</span>
                            <p style="font-weight: 600;">${cluster.memory_usage}%</p>
                        </div>
                        <div>
                            <span style="color: var(--text-secondary); font-size: 12px;">Endpoint</span>
                            <p style="font-weight: 600; font-size: 12px;">${cluster.endpoint || 'N/A'}</p>
                        </div>
                    </div>
                    
                    <div style="display: flex; gap: 8px;">
                        <button class="btn-primary btn-small" onclick="importGKECluster('${currentProjectId}', '${cluster.location}', '${cluster.name}')">
                            Import to Control Plane
                        </button>
                        <button class="btn-secondary btn-small" onclick="viewClusterDetails('${currentProjectId}', '${cluster.location}', '${cluster.name}')">
                            View Details
                        </button>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

// Display Resources
function displayResources(usage) {
    const container = document.getElementById('gcpResourcesList');
    
    if (!usage) {
        container.innerHTML = '<p class="empty-state">No resource data available</p>';
        return;
    }
    
    container.innerHTML = `
        <div style="display: grid; gap: 20px;">
            <div style="background: var(--bg-primary); padding: 20px; border-radius: 12px;">
                <h4 style="margin-bottom: 16px;">Compute Instances</h4>
                <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 20px;">
                    <div>
                        <span style="color: var(--text-secondary); font-size: 12px;">Total</span>
                        <p style="font-size: 24px; font-weight: 700;">${usage.total_instances || 0}</p>
                    </div>
                    <div>
                        <span style="color: var(--text-secondary); font-size: 12px;">Running</span>
                        <p style="font-size: 24px; font-weight: 700; color: var(--accent-green);">${usage.running_instances || 0}</p>
                    </div>
                    <div>
                        <span style="color: var(--text-secondary); font-size: 12px;">Stopped</span>
                        <p style="font-size: 24px; font-weight: 700; color: var(--accent-red);">${usage.stopped_instances || 0}</p>
                    </div>
                </div>
            </div>
            
            <div style="background: var(--bg-primary); padding: 20px; border-radius: 12px;">
                <h4 style="margin-bottom: 16px;">Storage & Network</h4>
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
                    <div>
                        <span style="color: var(--text-secondary); font-size: 12px;">Total Disks</span>
                        <p style="font-size: 24px; font-weight: 700;">${usage.total_disks || 0}</p>
                    </div>
                    <div>
                        <span style="color: var(--text-secondary); font-size: 12px;">Networks</span>
                        <p style="font-size: 24px; font-weight: 700;">${usage.total_networks || 0}</p>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Display Services
function displayServices(services) {
    const container = document.getElementById('gcpServicesList');
    
    if (!services || services.length === 0) {
        container.innerHTML = '<p class="empty-state">No enabled services found</p>';
        return;
    }
    
    container.innerHTML = `
        <div style="display: grid; gap: 12px;">
            ${services.slice(0, 20).map(service => `
                <div style="background: var(--bg-primary); padding: 16px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h5 style="margin-bottom: 4px;">${service.config.title || service.name}</h5>
                        <p style="font-size: 12px; color: var(--text-secondary);">${service.name}</p>
                    </div>
                    <span class="status-badge status-success">${service.state}</span>
                </div>
            `).join('')}
            ${services.length > 20 ? `<p style="text-align: center; color: var(--text-secondary); margin-top: 12px;">Showing 20 of ${services.length} services</p>` : ''}
        </div>
    `;
}

// Display Billing
function displayBilling(billing) {
    const container = document.getElementById('gcpBillingInfo');
    
    if (!billing) {
        container.innerHTML = '<p class="empty-state">No billing information available</p>';
        return;
    }
    
    container.innerHTML = `
        <div style="background: var(--bg-primary); padding: 24px; border-radius: 12px;">
            <div style="display: grid; gap: 20px;">
                <div>
                    <span style="color: var(--text-secondary); font-size: 13px;">Billing Enabled</span>
                    <p style="font-size: 20px; font-weight: 700; margin-top: 4px;">
                        ${billing.billing_enabled ? '✅ Yes' : '❌ No'}
                    </p>
                </div>
                <div>
                    <span style="color: var(--text-secondary); font-size: 13px;">Billing Account</span>
                    <p style="font-size: 16px; font-weight: 600; margin-top: 4px;">
                        ${billing.billing_account_name || 'Not linked'}
                    </p>
                </div>
                <div>
                    <span style="color: var(--text-secondary); font-size: 13px;">Project ID</span>
                    <p style="font-size: 16px; font-weight: 600; margin-top: 4px;">
                        ${billing.project_id}
                    </p>
                </div>
            </div>
        </div>
    `;
}

// View cluster details
async function viewClusterDetails(projectId, location, clusterName) {
    try {
        showToast('Loading cluster details...', 'info');
        const response = await API.getGKEClusterDetails(projectId, location, clusterName);
        
        if (response.success) {
            showToast('Cluster details loaded', 'success');
            // Could open a modal with details here
            console.log('Cluster details:', response.cluster);
        }
    } catch (error) {
        showToast('Failed to load cluster details', 'error');
    }
}