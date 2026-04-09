/**
 * Dashboard Logic
 * Handles dashboard data loading, charts, and statistics.
 */

let providerChart = null;
let healthChart = null;

// Load dashboard data
async function loadDashboardData() {
    try {
        // Fetch clusters and deployments in parallel
        const [clustersData, deploymentsData] = await Promise.all([
            API.getClusters(),
            API.getDeployments()
        ]);
        
        updateStats(clustersData.clusters, deploymentsData.deployments);
        updateCharts(clustersData.clusters);
        updateRecentActivity(deploymentsData.deployments);
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showToast('Failed to load dashboard data', 'error');
    }
}

// Update statistics cards
function updateStats(clusters, deployments) {
    const totalClusters = clusters.length;
    const healthyClusters = clusters.filter(c => c.status === 'healthy').length;
    const failedClusters = clusters.filter(c => c.status === 'unhealthy').length;
    const totalDeployments = deployments.length;
    
    document.getElementById('totalClusters').textContent = totalClusters;
    document.getElementById('healthyClusters').textContent = healthyClusters;
    document.getElementById('failedClusters').textContent = failedClusters;
    document.getElementById('totalDeployments').textContent = totalDeployments;
    
    // Update resource utilization (average across clusters)
    if (clusters.length > 0) {
        const avgCpu = clusters.reduce((sum, c) => sum + (c.cpu_usage || 0), 0) / clusters.length;
        const avgMemory = clusters.reduce((sum, c) => sum + (c.memory_usage || 0), 0) / clusters.length;
        
        document.getElementById('cpuMeter').style.width = `${avgCpu}%`;
        document.getElementById('cpuValue').textContent = `${avgCpu.toFixed(1)}%`;
        document.getElementById('memoryMeter').style.width = `${avgMemory}%`;
        document.getElementById('memoryValue').textContent = `${avgMemory.toFixed(1)}%`;
    }
}

// Update charts
function updateCharts(clusters) {
    updateProviderChart(clusters);
    updateHealthChart(clusters);
}

// Provider distribution chart
function updateProviderChart(clusters) {
    const providerCounts = {
        'GKE': clusters.filter(c => c.provider === 'gke').length,
        'EKS': clusters.filter(c => c.provider === 'eks').length,
        'AKS': clusters.filter(c => c.provider === 'aks').length
    };
    
    const ctx = document.getElementById('providerChart').getContext('2d');
    
    if (providerChart) {
        providerChart.destroy();
    }
    
    providerChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(providerCounts),
            datasets: [{
                data: Object.values(providerCounts),
                backgroundColor: [
                    'rgba(102, 126, 234, 0.8)',
                    'rgba(66, 153, 225, 0.8)',
                    'rgba(237, 137, 54, 0.8)'
                ],
                borderColor: [
                    'rgba(102, 126, 234, 1)',
                    'rgba(66, 153, 225, 1)',
                    'rgba(237, 137, 54, 1)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#ffffff',
                        padding: 20,
                        font: {
                            size: 12
                        }
                    }
                }
            }
        }
    });
}

// Health status chart
function updateHealthChart(clusters) {
    const healthyCount = clusters.filter(c => c.status === 'healthy').length;
    const unhealthyCount = clusters.filter(c => c.status === 'unhealthy').length;
    const pendingCount = clusters.filter(c => c.status === 'pending').length;
    
    const ctx = document.getElementById('healthChart').getContext('2d');
    
    if (healthChart) {
        healthChart.destroy();
    }
    
    healthChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Healthy', 'Unhealthy', 'Pending'],
            datasets: [{
                label: 'Clusters',
                data: [healthyCount, unhealthyCount, pendingCount],
                backgroundColor: [
                    'rgba(72, 187, 120, 0.8)',
                    'rgba(245, 101, 101, 0.8)',
                    'rgba(237, 137, 54, 0.8)'
                ],
                borderColor: [
                    'rgba(72, 187, 120, 1)',
                    'rgba(245, 101, 101, 1)',
                    'rgba(237, 137, 54, 1)'
                ],
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#a0aec0',
                        stepSize: 1
                    },
                    grid: {
                        color: 'rgba(45, 55, 72, 0.5)'
                    }
                },
                x: {
                    ticks: {
                        color: '#a0aec0'
                    },
                    grid: {
                        display: false
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// Update recent activity table
function updateRecentActivity(deployments) {
    const tbody = document.getElementById('recentActivity');
    
    if (!deployments || deployments.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-state">No recent activity</td></tr>';
        return;
    }
    
    const recentDeployments = deployments.slice(0, 10);
    
    tbody.innerHTML = recentDeployments.map(deployment => `
        <tr>
            <td>${deployment.manifest_name}</td>
            <td>${deployment.cluster_name}</td>
            <td><span class="status-badge ${getStatusBadgeClass(deployment.status)}">${deployment.status}</span></td>
            <td>${formatDate(deployment.deployed_at)}</td>
        </tr>
    `).join('');
}

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadDashboardData();
    
    // Auto-refresh every 30 seconds
    setInterval(loadDashboardData, 30000);
});
