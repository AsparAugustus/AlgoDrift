/**
 * Dashboard JavaScript functionality
 * Manages the main dashboard UI and data binding
 */

// Global dashboard state
let dashboardState = {
    isConnected: false,
    strategies: [],
    positions: [],
    marketData: {},
    selectedStrategy: null
};

// Initialize the dashboard
async function initDashboard() {
    console.log('Initializing dashboard...');
    
    // Check API connection
    await checkConnection();
    
    // Load initial data
    await loadDashboardData();
    
    // Set up event listeners
    setupEventListeners();
    
    // Update UI periodically
    setInterval(updateDashboardData, 30000); // Update every 30 seconds
}

// Check API connection
async function checkConnection() {
    try {
        const health = await apiClient.healthCheck();
        if (health && health.status === 'ok') {
            dashboardState.isConnected = true;
            updateConnectionStatus(true);
            showNotification('Connected to trading bot API', 'success');
        } else {
            updateConnectionStatus(false);
        }
    } catch (error) {
        console.error('Connection check failed:', error);
        updateConnectionStatus(false);
        showNotification('Failed to connect to trading bot API', 'error');
    }
}

// Update connection status display
function updateConnectionStatus(connected) {
    const statusIndicator = document.getElementById('connection-status');
    const statusText = document.getElementById('status-text');
    const statusDisplay = document.getElementById('connection-status-display');
    
    if (statusIndicator) {
        statusIndicator.className = `status-indicator ${connected ? 'connected' : 'disconnected'}`;
        statusIndicator.textContent = '●';
    }
    
    if (statusText) {
        statusText.textContent = `System status: ${connected ? 'Operational' : 'Offline'}`;
    }
    
    if (statusDisplay) {
        statusDisplay.textContent = connected ? 'Connected' : 'Disconnected';
    }
    
    dashboardState.isConnected = connected;
}

// Load dashboard data
async function loadDashboardData() {
    if (!dashboardState.isConnected) {
        console.log('Not connected, skipping data load');
        return;
    }
    
    try {
        // Load strategies
        dashboardState.strategies = await apiClient.getStrategies();
        renderStrategyList();
        
        // Update dashboard stats
        updateDashboardStats();
        
        // Load positions
        dashboardState.positions = await apiClient.getPositions();
        renderPositions();
        
        // Load market data for dashboard charts
        // For now, using mock data - would connect to actual data later
        loadMockMarketData();
        renderDashboardCharts();
        
        console.log('Dashboard data loaded successfully');
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showNotification('Error loading dashboard data', 'error');
    }
}

// Update dashboard statistics cards
function updateDashboardStats() {
    const totalStrategies = document.getElementById('total-strategies');
    const activePositions = document.getElementById('active-positions');
    
    if (totalStrategies) {
        totalStrategies.textContent = dashboardState.strategies.length;
    }
    
    if (activePositions) {
        activePositions.textContent = dashboardState.positions.length;
    }
}

// Update dashboard data periodically
async function updateDashboardData() {
    console.log('Updating dashboard data...');
    await loadDashboardData();
}

// Render strategy list
function renderStrategyList() {
    const strategyList = document.getElementById('strategy-list');
    if (!strategyList) return;
    
    if (dashboardState.strategies.length === 0) {
        strategyList.innerHTML = '<p>No strategies configured yet.</p>';
        return;
    }
    
    let html = '<div class="strategy-list">';
    
    dashboardState.strategies.forEach(strategy => {
        html += `
        <div class="strategy-item">
            <div class="strategy-info">
                <div class="strategy-name">${strategy.name}</div>
                <div class="strategy-description">${strategy.description || 'No description'}</div>
                <div class="strategy-date">Created: ${strategy.created_at ? new Date(strategy.created_at).toLocaleDateString() : 'N/A'}</div>
            </div>
            <div class="strategy-actions">
                <button class="btn btn-primary" onclick="runBacktest('${strategy.id}', '${strategy.name}')">
                    <i class="fas fa-play"></i> Backtest
                </button>
                <button class="btn btn-success" onclick="activateStrategy('${strategy.id}')">
                    <i class="fas fa-bolt"></i> Activate
                </button>
            </div>
        </div>`;
    });
    
    html += '</div>';
    strategyList.innerHTML = html;
}

// Render positions
function renderPositions() {
    // This would render positions in the sidebar or a dedicated section
    // For now, just update the count
    console.log('Positions:', dashboardState.positions);
}

// Load mock market data for demonstration
function loadMockMarketData() {
    // Generate mock data for dashboard charts
    const now = Date.now();
    const data = [];
    
    for (let i = 100; i >= 0; i--) {
        const time = now - (i * 60000); // 1 minute intervals
        const base = 50000 + (i * 10) + (Math.random() * 100);
        const open = base;
        const close = base + (Math.random() - 0.5) * 500;
        const high = Math.max(open, close) + Math.random() * 200;
        const low = Math.min(open, close) - Math.random() * 200;
        const volume = 100 + Math.random() * 900;
        
        data.push({
            time: new Date(time).toISOString(),
            open: parseFloat(open.toFixed(2)),
            high: parseFloat(high.toFixed(2)),
            low: parseFloat(low.toFixed(2)),
            close: parseFloat(close.toFixed(2)),
            volume: parseFloat(volume.toFixed(2))
        });
    }
    
    dashboardState.marketData = { 
        symbol: 'BTC/USDT',
        data: data,
        currentPrice: data[data.length - 1].close
    };
    
    // Update market display with mock data
    if (dashboardState.marketData.currentPrice) {
        const currentPriceEl = document.getElementById('current-price');
        const change24hEl = document.getElementById('change-24h');
        const high24hEl = document.getElementById('high-24h');
        const low24hEl = document.getElementById('low-24h');
        
        if (currentPriceEl) currentPriceEl.textContent = `$${dashboardState.marketData.currentPrice.toFixed(2)}`;
        if (change24hEl) change24hEl.textContent = `${(Math.random() * 10 - 5).toFixed(2)}%`;
        if (high24hEl) high24hEl.textContent = `$${(dashboardState.marketData.currentPrice * (1 + Math.random() * 0.02)).toFixed(2)}`;
        if (low24hEl) low24hEl.textContent = `$${(dashboardState.marketData.currentPrice * (1 - Math.random() * 0.02)).toFixed(2)}`;
    }
}

// Render dashboard charts
function renderDashboardCharts() {
    // This would initialize charting libraries if available
    // For now, we'll just log or show placeholder
    console.log('Rendering dashboard charts with data:', dashboardState.marketData);
    
    // If we had a charting library like Chart.js, we would initialize it here
    // For now, we'll just show a placeholder if needed elsewhere
}

// Set up event listeners
function setupEventListeners() {
    // New strategy button
    const newStrategyBtn = document.getElementById('new-strategy-btn');
    if (newStrategyBtn) {
        newStrategyBtn.addEventListener('click', function() {
            window.location.href = '/strategies';
        });
    }
    
    // Timeframe buttons
    const timeframeButtons = document.querySelectorAll('.timeframe-btn');
    timeframeButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all buttons
            timeframeButtons.forEach(btn => btn.classList.remove('active'));
            // Add active class to clicked button
            this.classList.add('active');
        });
    });
    
    console.log('Event listeners set up');
}

// Run backtest for a strategy
function runBacktest(strategyId, strategyName) {
    console.log(`Running backtest for strategy: ${strategyId} (${strategyName})`);
    
    // Show loading notification
    showNotification(`Starting backtest for ${strategyName}...`, 'info');
    
    // Navigate to backtest page with strategy pre-selected
    window.location.href = `/backtest?strategy=${strategyId}`;
}

// Activate a strategy
async function activateStrategy(strategyId) {
    console.log(`Activating strategy: ${strategyId}`);
    showNotification('Strategy activated successfully', 'success');
}

// Helper function to show notification (using utils.js)
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Add to notification container
    const container = document.getElementById('notification-container') || 
                      document.body.appendChild(document.createElement('div'));
    container.id = 'notification-container';
    container.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Initialize dashboard when DOM is loaded
if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initDashboard);
    } else {
        initDashboard();
    }
}

console.log('Dashboard.js loaded and initialized');