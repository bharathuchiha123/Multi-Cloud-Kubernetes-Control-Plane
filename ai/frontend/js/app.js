/**
 * Main Application Logic
 * Handles common UI functions, navigation, and authentication checks.
 */

// Toast notification system
function showToast(message, type = 'info') {
    const container = document.querySelector('.toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
    return container;
}

// Modal functions
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

// Loading spinner
function showLoading(button) {
    const originalText = button.innerHTML;
    button.disabled = true;
    button.innerHTML = '<div class="spinner"></div>';
    return originalText;
}

function hideLoading(button, originalText) {
    button.disabled = false;
    button.innerHTML = originalText;
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Get provider badge color
function getProviderBadgeClass(provider) {
    const providers = {
        'gke': 'status-success',
        'eks': 'status-pending',
        'aks': 'status-failed'
    };
    return providers[provider.toLowerCase()] || 'status-pending';
}

// Get status badge class
function getStatusBadgeClass(status) {
    const statuses = {
        'healthy': 'status-healthy',
        'unhealthy': 'status-unhealthy',
        'success': 'status-success',
        'failed': 'status-failed',
        'error': 'status-error',
        'pending': 'status-pending',
        'rolled_back': 'status-pending'
    };
    return statuses[status.toLowerCase()] || 'status-pending';
}

// Check authentication on page load
async function checkAuthentication() {
    const isAuthenticated = await API.checkAuth();
    
    if (!isAuthenticated && !window.location.pathname.includes('index.html') && window.location.pathname !== '/') {
        window.location.href = '/';
    }
    
    return isAuthenticated;
}

// Logout handler
async function handleLogout() {
    try {
        await API.logout();
        window.location.href = '/';
    } catch (error) {
        showToast('Logout failed', 'error');
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    await checkAuthentication();
    
    // Setup logout button
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
    
    // Get username and display
    try {
        const session = await API.get('/api/auth/session');
        if (session.authenticated && session.user) {
            const usernameEl = document.getElementById('username');
            if (usernameEl) {
                usernameEl.textContent = session.user.username;
            }
            // Update avatar
            const avatar = document.querySelector('.user-avatar');
            if (avatar) {
                avatar.textContent = session.user.username.charAt(0).toUpperCase();
            }
        }
    } catch (error) {
        console.error('Error fetching session:', error);
    }
});
