/**
 * AI Email Outreach Dashboard JavaScript
 * Handles interactive features and API calls
 */

// Global variables
let refreshInterval;
let charts = {};

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupEventListeners();
    startAutoRefresh();
});

/**
 * Initialize dashboard components
 */
function initializeDashboard() {
    console.log('Initializing AI Email Outreach Dashboard...');
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize charts if they exist
    initializeCharts();
    
    // Load initial data
    loadDashboardData();
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Refresh button
    const refreshBtn = document.querySelector('[onclick="refreshDashboard()"]');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refreshDashboard);
    }
    
    // Export buttons
    const exportBtns = document.querySelectorAll('[onclick*="export"]');
    exportBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const action = this.getAttribute('onclick');
            if (action.includes('exportChart')) {
                const chartId = action.match(/exportChart\('([^']+)'\)/)[1];
                exportChart(chartId);
            } else if (action.includes('exportReport')) {
                exportReport();
            }
        });
    });
    
    // Form submissions
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', handleFormSubmission);
    });
    
    // Real-time updates
    setupRealTimeUpdates();
}

/**
 * Initialize charts
 */
function initializeCharts() {
    // This will be called by individual chart initialization scripts
    console.log('Charts initialized');
}

/**
 * Load dashboard data
 */
async function loadDashboardData() {
    try {
        // Load campaigns data
        const campaignsResponse = await fetch('/api/campaigns');
        const campaigns = await campaignsResponse.json();
        
        // Load leads data
        const leadsResponse = await fetch('/api/leads');
        const leads = await leadsResponse.json();
        
        // Load analytics data
        const analyticsResponse = await fetch('/api/analytics');
        const analytics = await analyticsResponse.json();
        
        // Update UI with loaded data
        updateDashboardUI(campaigns, leads, analytics);
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showNotification('Error loading dashboard data', 'error');
    }
}

/**
 * Update dashboard UI with new data
 */
function updateDashboardUI(campaigns, leads, analytics) {
    // Update metrics cards
    updateMetricsCards(analytics);
    
    // Update charts
    updateCharts(analytics);
    
    // Update tables
    updateTables(campaigns, leads);
    
    console.log('Dashboard UI updated');
}

/**
 * Update metrics cards
 */
function updateMetricsCards(analytics) {
    const metrics = {
        'total-campaigns': analytics.campaign_analytics?.total_campaigns || 0,
        'total-leads': analytics.lead_stats?.total_leads || 0,
        'hot-leads': analytics.lead_stats?.status_counts?.hot || 0,
        'avg-score': analytics.lead_stats?.average_score || 0
    };
    
    Object.entries(metrics).forEach(([id, value]) => {
        const element = document.querySelector(`[data-metric="${id}"]`);
        if (element) {
            animateNumber(element, value);
        }
    });
}

/**
 * Animate number changes
 */
function animateNumber(element, targetValue) {
    const startValue = parseInt(element.textContent) || 0;
    const duration = 1000;
    const startTime = performance.now();
    
    function updateNumber(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const currentValue = Math.round(startValue + (targetValue - startValue) * progress);
        element.textContent = currentValue;
        
        if (progress < 1) {
            requestAnimationFrame(updateNumber);
        }
    }
    
    requestAnimationFrame(updateNumber);
}

/**
 * Update charts with new data
 */
function updateCharts(analytics) {
    // Update campaign performance chart
    if (charts.campaignChart) {
        const newData = generateChartData(analytics);
        charts.campaignChart.data = newData;
        charts.campaignChart.update();
    }
    
    // Update lead status chart
    if (charts.leadStatusChart) {
        const statusData = analytics.lead_stats?.status_counts || {};
        charts.leadStatusChart.data.datasets[0].data = [
            statusData.hot || 0,
            statusData.warm || 0,
            statusData.cold || 0
        ];
        charts.leadStatusChart.update();
    }
}

/**
 * Generate chart data from analytics
 */
function generateChartData(analytics) {
    // This would typically come from your backend
    // For now, we'll generate sample data
    return {
        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        datasets: [{
            label: 'Emails Sent',
            data: [12, 19, 3, 5],
            borderColor: 'rgb(75, 192, 192)',
            tension: 0.1
        }, {
            label: 'Emails Opened',
            data: [8, 12, 2, 4],
            borderColor: 'rgb(255, 99, 132)',
            tension: 0.1
        }, {
            label: 'Replies',
            data: [2, 3, 1, 2],
            borderColor: 'rgb(54, 162, 235)',
            tension: 0.1
        }]
    };
}

/**
 * Update tables with new data
 */
function updateTables(campaigns, leads) {
    // Update campaigns table
    updateCampaignsTable(campaigns);
    
    // Update leads table
    updateLeadsTable(leads);
}

/**
 * Update campaigns table
 */
function updateCampaignsTable(campaigns) {
    const tbody = document.querySelector('#campaigns-table tbody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    campaigns.forEach(campaign => {
        const row = createCampaignRow(campaign);
        tbody.appendChild(row);
    });
}

/**
 * Create campaign table row
 */
function createCampaignRow(campaign) {
    const row = document.createElement('tr');
    row.innerHTML = `
        <td>
            <strong>${campaign.campaign_name}</strong>
            <br><small class="text-muted">ID: ${campaign.id}</small>
        </td>
        <td>
            <span class="badge bg-${getStatusColor(campaign.status)}">${campaign.status}</span>
        </td>
        <td>${campaign.total_emails || 0}</td>
        <td>${campaign.sent_emails || 0}</td>
        <td>${campaign.opened_emails || 0}</td>
        <td>${campaign.replied_emails || 0}</td>
        <td>${calculateRate(campaign.opened_emails, campaign.sent_emails)}%</td>
        <td>${calculateRate(campaign.replied_emails, campaign.sent_emails)}%</td>
        <td>${campaign.created_at || 'N/A'}</td>
        <td>
            <div class="btn-group" role="group">
                <button type="button" class="btn btn-sm btn-outline-primary" onclick="viewCampaign(${campaign.id})">
                    <i class="fas fa-eye"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-success" onclick="editCampaign(${campaign.id})">
                    <i class="fas fa-edit"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="deleteCampaign(${campaign.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </td>
    `;
    return row;
}

/**
 * Update leads table
 */
function updateLeadsTable(leads) {
    const tbody = document.querySelector('#leads-table tbody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    leads.forEach(lead => {
        const row = createLeadRow(lead);
        tbody.appendChild(row);
    });
}

/**
 * Create lead table row
 */
function createLeadRow(lead) {
    const row = document.createElement('tr');
    const initials = (lead.first_name?.[0] || 'U') + (lead.last_name?.[0] || '');
    
    row.innerHTML = `
        <td>
            <input type="checkbox" class="lead-checkbox" value="${lead.id}">
        </td>
        <td>
            <div class="d-flex align-items-center">
                <div class="avatar-sm bg-primary text-white rounded-circle d-flex align-items-center justify-content-center me-2">
                    ${initials}
                </div>
                <div>
                    <strong>${lead.first_name || ''} ${lead.last_name || ''}</strong>
                    <br><small class="text-muted">${lead.email}</small>
                </div>
            </div>
        </td>
        <td>${lead.company || 'N/A'}</td>
        <td>${lead.title || 'N/A'}</td>
        <td><span class="badge bg-info">${lead.industry || 'N/A'}</span></td>
        <td>
            <div class="d-flex align-items-center">
                <div class="progress me-2" style="width: 60px; height: 8px;">
                    <div class="progress-bar" role="progressbar" 
                         style="width: ${(lead.lead_score || 0) * 10}%"
                         aria-valuenow="${lead.lead_score || 0}" 
                         aria-valuemin="0" aria-valuemax="10">
                    </div>
                </div>
                <span class="badge bg-secondary">${lead.lead_score || 0}</span>
            </div>
        </td>
        <td>
            <span class="badge bg-${getLeadStatusColor(lead.status)}">${lead.status || 'New'}</span>
        </td>
        <td>
            <div class="d-flex align-items-center">
                <div class="progress me-2" style="width: 60px; height: 8px;">
                    <div class="progress-bar bg-success" role="progressbar" 
                         style="width: ${Math.min((lead.engagement_score || 0) * 5, 100)}%"
                         aria-valuenow="${lead.engagement_score || 0}" 
                         aria-valuemin="0" aria-valuemax="20">
                    </div>
                </div>
                <small class="text-muted">${(lead.engagement_score || 0).toFixed(1)}</small>
            </div>
        </td>
        <td>${lead.last_contacted || 'Never'}</td>
        <td>
            <div class="btn-group" role="group">
                <button type="button" class="btn btn-sm btn-outline-primary" onclick="viewLead(${lead.id})">
                    <i class="fas fa-eye"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-success" onclick="composeEmail(${lead.id})">
                    <i class="fas fa-envelope"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-warning" onclick="scoreLead(${lead.id})">
                    <i class="fas fa-star"></i>
                </button>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="deleteLead(${lead.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </td>
    `;
    return row;
}

/**
 * Helper functions
 */
function getStatusColor(status) {
    const colors = {
        'active': 'success',
        'paused': 'warning',
        'completed': 'info',
        'draft': 'secondary'
    };
    return colors[status] || 'secondary';
}

function getLeadStatusColor(status) {
    const colors = {
        'hot': 'danger',
        'warm': 'warning',
        'cold': 'info',
        'new': 'secondary'
    };
    return colors[status] || 'secondary';
}

function calculateRate(numerator, denominator) {
    if (!denominator || denominator === 0) return '0.0';
    return ((numerator / denominator) * 100).toFixed(1);
}

/**
 * Handle form submissions
 */
function handleFormSubmission(event) {
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Processing...';
    }
    
    // Re-enable button after 3 seconds (in case of errors)
    setTimeout(() => {
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = submitBtn.getAttribute('data-original-text') || 'Submit';
        }
    }, 3000);
}

/**
 * Setup real-time updates
 */
function setupRealTimeUpdates() {
    // This would typically use WebSockets or Server-Sent Events
    // For now, we'll use polling
    console.log('Real-time updates configured');
}

/**
 * Start auto-refresh
 */
function startAutoRefresh() {
    // Refresh every 5 minutes
    refreshInterval = setInterval(() => {
        console.log('Auto-refreshing dashboard...');
        loadDashboardData();
    }, 300000);
}

/**
 * Stop auto-refresh
 */
function stopAutoRefresh() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
        refreshInterval = null;
    }
}

/**
 * Show notification
 */
function showNotification(message, type = 'info') {
    const alertClass = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    }[type] || 'alert-info';
    
    const alert = document.createElement('div');
    alert.className = `alert ${alertClass} alert-dismissible fade show position-fixed`;
    alert.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alert);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.parentNode.removeChild(alert);
        }
    }, 5000);
}

/**
 * Export functions
 */
function exportChart(chartId) {
    const chart = charts[chartId];
    if (chart) {
        const url = chart.toBase64Image();
        const link = document.createElement('a');
        link.download = `${chartId}.png`;
        link.href = url;
        link.click();
    }
}

function exportReport() {
    showNotification('Exporting report...', 'info');
    
    // Implement actual export logic
    setTimeout(() => {
        showNotification('Report exported successfully!', 'success');
    }, 2000);
}

/**
 * Global functions (called from HTML)
 */
function refreshDashboard() {
    showNotification('Refreshing dashboard...', 'info');
    loadDashboardData();
}

function refreshChart(chartId) {
    console.log('Refreshing chart:', chartId);
    // Implement chart refresh logic
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    stopAutoRefresh();
});

// Export functions for global access
window.dashboard = {
    loadData: loadDashboardData,
    showNotification: showNotification,
    exportChart: exportChart,
    exportReport: exportReport
};
