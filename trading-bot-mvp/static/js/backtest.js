/**
 * Backtesting JavaScript functionality
 * Handles running backtests and displaying results
 */

// Global state for backtesting
let backtestState = {
    strategies: [],
    currentResults: null,
    isRunning: false
};

// Initialize backtesting interface
async function initBacktesting() {
    console.log('Initializing backtesting interface...');
    
    // Load available strategies
    await loadStrategiesForBacktest();
    
    // Set up event listeners
    setupBacktestEventListeners();
    
    // Set default dates
    setDefaultDates();
}

// Load strategies for backtesting
async function loadStrategiesForBacktest() {
    try {
        backtestState.strategies = await apiClient.getStrategies();
        populateStrategySelector();
    } catch (error) {
        console.error('Error loading strategies for backtest:', error);
        showNotification('Error loading strategies', 'error');
    }
}

// Populate strategy selector dropdown
function populateStrategySelector() {
    const selector = document.getElementById('backtest-strategy');
    if (!selector) return;
    
    selector.innerHTML = '<option value="">Select a strategy...</option>';
    
    backtestState.strategies.forEach(strategy => {
        const option = document.createElement('option');
        option.value = strategy.id;
        option.textContent = strategy.name;
        selector.appendChild(option);
    });
}

// Set default dates (last 30 days)
function setDefaultDates() {
    const endDate = new Date();
    const startDate = new Date();
    startDate.setDate(endDate.getDate() - 30);
    
    // Format as YYYY-MM-DD
    const formatDate = (date) => {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    };
    
    const startInput = document.getElementById('backtest-start');
    const endInput = document.getElementById('backtest-end');
    
    if (startInput) startInput.value = formatDate(startDate);
    if (endInput) endInput.value = formatDate(endDate);
}

// Set up event listeners
function setupBacktestEventListeners() {
    const runBtn = document.getElementById('run-backtest-btn');
    if (runBtn) {
        runBtn.addEventListener('click', runBacktest);
    }
}

// Run backtest
async function runBacktest() {
    const strategyId = document.getElementById('backtest-strategy').value;
    const symbol = document.getElementById('backtest-symbol').value;
    const startDate = document.getElementById('backtest-start').value;
    const endDate = document.getElementById('backtest-end').value;
    const initialCapital = parseFloat(document.getElementById('backtest-capital').value);
    
    // Validate inputs
    if (!strategyId) {
        showNotification('Please select a strategy', 'error');
        return;
    }
    
    if (!symbol) {
        showNotification('Please enter a trading pair (e.g., BTC/USDT)', 'error');
        return;
    }
    
    if (!startDate || !endDate) {
        showNotification('Please select both start and end dates', 'error');
        return;
    }
    
    if (initialCapital <= 0) {
        showNotification('Please enter a valid initial capital amount', 'error');
        return;
    }
    
    // Check if backtest is already running
    if (backtestState.isRunning) {
        showNotification('A backtest is already running', 'warning');
        return;
    }
    
    backtestState.isRunning = true;
    
    try {
        // Show loading notification
        showNotification('Running backtest...', 'info');
        
        // Run the backtest via API
        const results = await apiClient.runBacktest(
            strategyId,
            symbol,
            startDate,
            endDate,
            initialCapital
        );
        
        if (results && results.metrics) {
            backtestState.currentResults = results;
            renderBacktestResults(results);
            showNotification('Backtest completed successfully', 'success');
        } else {
            showNotification('Backtest failed to complete', 'error');
        }
    } catch (error) {
        console.error('Error running backtest:', error);
        showNotification('Error running backtest', 'error');
    } finally {
        backtestState.isRunning = false;
    }
}

// Render backtest results
function renderBacktestResults(results) {
    // Show results section
    const resultsSection = document.getElementById('backtest-results');
    const placeholder = document.getElementById('backtest-placeholder');
    
    if (resultsSection) resultsSection.style.display = 'block';
    if (placeholder) placeholder.style.display = 'none';
    
    // Update metrics
    if (results.metrics) {
        document.getElementById('total-return').textContent = 
            results.metrics.total_return_pct ? results.metrics.total_return_pct.toFixed(2) + '%' : '0.00%';
        document.getElementById('win-rate').textContent = 
            results.metrics.win_rate ? results.metrics.win_rate.toFixed(2) + '%' : '0.00%';
        document.getElementById('max-drawdown').textContent = 
            results.metrics.max_drawdown_pct ? results.metrics.max_drawdown_pct.toFixed(2) + '%' : '0.00%';
        document.getElementById('profit-factor').textContent = 
            results.metrics.profit_factor ? results.metrics.profit_factor.toFixed(2) : '0.00';
    }
    
    // Render trade history if available
    if (results.trades && results.trades.length > 0) {
        renderTradeHistory(results.trades);
    }
    
    // Render visualization chart with price action and equity curve
    renderBacktestChart(results);

    console.log('Backtest results:', results);
}

// Render trade history
function renderTradeHistory(trades) {
    const tbody = document.getElementById('trades-tbody');
    if (!tbody) return;
    
    // Clear existing rows
    tbody.innerHTML = '';
    
    // Add trade rows
    trades.forEach(trade => {
        const row = document.createElement('tr');
        
        // Format the trade data for display
        const time = trade.entry_time ? new Date(trade.entry_time).toLocaleString() : 'N/A';
        const pnl = trade.pnl || 0;
        const pnlPercent = trade.pnl_pct ? trade.pnl_pct : 0;
        
        row.innerHTML = `
            <td>${time}</td>
            <td>${trade.symbol || 'N/A'}</td>
            <td>${trade.side || 'N/A'}</td>
            <td>${trade.quantity ? parseFloat(trade.quantity).toFixed(6) : 'N/A'}</td>
            <td>${trade.entry_price ? parseFloat(trade.entry_price).toFixed(2) : 'N/A'}</td>
            <td>${trade.exit_price ? parseFloat(trade.exit_price).toFixed(2) : 'N/A'}</td>
            <td class="${pnl >= 0 ? 'price-change up' : 'price-change down'}">${formatCurrency(pnl)}</td>
            <td class="${pnlPercent >= 0 ? 'price-change up' : 'price-change down'}">${pnlPercent.toFixed(2)}%</td>
        `;
        
        tbody.appendChild(row);
    });
}

// Format currency values
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 8
    }).format(value);
}

// Show notification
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

// Render backtest visualization with price action and equity curve
function renderBacktestChart(results) {
    const chartContainer = document.getElementById('price-equity-chart');
    if (!chartContainer) {
        console.warn('Chart container not found');
        return;
    }

    // Check if we have the required data for charting
    if (!results.price_data || !results.equity_curve) {
        // Fallback: check if data is under different field names
        if (!results.price_data) {
            // Check common alternative field names
            if (results.data) results.price_data = results.data;
            else if (results.ohlc) results.price_data = results.ohlc;
            else if (results.ohlcv) results.price_data = results.ohlcv;
        }
        if (!results.equity_curve) {
            // Check for alternative field names
            if (results.equity_curve) results.equity_curve = results.equity_curve;
            else if (results.portfolio_value) results.equity_curve = results.portfolio_value;
            else if (results.balance_history) results.equity_curve = results.balance_history;
        }
    }

    if (!results.price_data || !results.equity_curve) {
        console.warn('No chart data provided in backtest results');
        if (chartContainer) {
            chartContainer.innerHTML = '<p>No chart data available for visualization.</p>';
        }
        return;
    }

    // Extract data from results
    const timestamps = results.price_data.timestamps || 
                       results.price_data.timestamp || 
                       results.price_data.time || 
                       Array.from({length: results.equity_curve.length}, (_, i) => `Period ${i}`); // Fallback
    const prices = results.price_data.close || 
                   results.price_data.prices || 
                   Array.from({length: timestamps.length}, (_, i) => 30000 + i * 10); // Fallback
    const equityCurve = results.equity_curve;
    const trades = results.trades || [];

    // Prepare price trace
    const priceTrace = {
        x: timestamps,
        y: prices,
        type: 'scatter',
        mode: 'lines',
        name: 'Price',
        line: { color: '#3498db', width: 1 },
        yaxis: 'y'
    };

    // Prepare equity curve trace
    const equityTrace = {
        x: Array.from({length: equityCurve.length}, (_, i) => timestamps[Math.min(i, timestamps.length - 1)]),
        y: equityCurve,
        type: 'scatter',
        mode: 'lines',
        name: 'Equity Curve',
        line: { color: '#2ecc71', width: 2 },
        yaxis: 'y2'
    };

    // Process trades to create market markers
    const buyTrades = { 
        x: [], 
        y: [], 
        text: [], 
        mode: 'markers', 
        name: 'Open Long', 
        marker: { 
            color: 'green', 
            size: 12, 
            symbol: 'triangle-up', 
            line: { color: 'black', width: 1 } 
        },
        hovertemplate: '%{text}<extra>Open Long</extra>'
    };
    
    const sellTrades = { 
        x: [], 
        y: [], 
        text: [], 
        mode: 'markers', 
        name: 'Close Position', 
        marker: { 
            color: 'red', 
            size: 12, 
            symbol: 'triangle-down', 
            line: { color: 'black', width: 1 } 
        },
        hovertemplate: '%{text}<extra>Close Position</extra>'
    };

    trades.forEach(trade => {
        // Find the corresponding timestamp for this trade
        if (!trade.entry_time) return; // Skip if no entry time
        
        const entryTime = new Date(trade.entry_time);
        let entryIdx = -1;
        
        // Find closest index in our timestamp array
        for (let i = 0; i < timestamps.length; i++) {
            const ts = new Date(timestamps[i]);
            // Use 2-hour tolerance
            if (Math.abs(ts.getTime() - entryTime.getTime()) < 2 * 60 * 60 * 1000) {
                entryIdx = i;
                break;
            }
        }
        
        if (entryIdx !== -1 && prices[entryIdx] !== undefined) {
            buyTrades.x.push(timestamps[entryIdx]);
            buyTrades.y.push(prices[entryIdx]);
            buyTrades.text.push(`OPEN LONG<br>Price: $${prices[entryIdx]?.toFixed(2) || 'N/A'}<br>Time: ${entryTime.toLocaleString()}`);
        }
        
        // Process exit markers if available
        if (trade.exit_time) {
            const exitTime = new Date(trade.exit_time);
            let exitIdx = -1;
            
            for (let i = 0; i < timestamps.length; i++) {
                const ts = new Date(timestamps[i]);
                if (Math.abs(ts.getTime() - exitTime.getTime()) < 2 * 60 * 60 * 1000) { // 2 hour tolerance
                    exitIdx = i;
                    break;
                }
            }
            
            if (exitIdx !== -1 && prices[exitIdx] !== undefined) {
                sellTrades.x.push(timestamps[exitIdx]);
                sellTrades.y.push(prices[exitIdx]);
                sellTrades.text.push(`CLOSE POS<br>Price: $${prices[exitIdx]?.toFixed(2) || 'N/A'}<br>Time: ${exitTime.toLocaleString()}`);
            }
        }
    });

    // Prepare layout
    const layout = {
        title: 'Backtest Results: Price Action and Portfolio Equity',
        height: 500,
        showlegend: true,
        xaxis: {
            title: 'Time',
            rangeslider: { visible: true },
            type: 'date'
        },
        yaxis: {
            title: 'Price (USDT)',
            side: 'left'
        },
        yaxis2: {
            title: 'Portfolio Value (USDT)',
            side: 'right',
            overlaying: 'y',
            position: 1.0
        },
        hovermode: 'x unified'
    };

    // Combine all traces
    const data = [priceTrace, equityTrace];
    if (buyTrades.x.length > 0) data.push(buyTrades);
    if (sellTrades.x.length > 0) data.push(sellTrades);

    // Create the plot using Plotly if available, otherwise provide fallback
    if (typeof Plotly !== 'undefined') {
        Plotly.newPlot(chartContainer, data, layout, { responsive: true });
    } else {
        // Fallback visualization
        chartContainer.innerHTML = `
            <div>
                <h4>Backtest Results Visualization</h4>
                <p>Price Chart: ${prices.length} data points</p>
                <p>Equity Curve: ${equityCurve.length} data points</p>
                <p>Trades: ${trades.length} transactions</p>
                <div style="font-style: italic; color: #666; margin-top: 10px;">
                    Note: Interactive chart requires Plotly.js. 
                    Please include the Plotly script in your HTML head.
                </div>
            </div>
        `;
    }
    
    // Also render the separate equity curve chart
    renderEquityCurveOnly(results);
}

// Render equity curve only chart
function renderEquityCurveOnly(results) {
    const chartContainer = document.getElementById('equity-curve-chart');
    if (!chartContainer) return;
    
    if (!results.equity_curve) {
        console.warn('No equity curve data for single chart');
        chartContainer.innerHTML = '<p>No equity curve data available.</p>';
        return;
    }
    
    // Use the same timestamps as the main chart
    const timestamps = results.price_data?.timestamps || 
                      results.price_data?.timestamp || 
                      results.price_data?.time || 
                      Array.from({length: results.equity_curve.length}, (_, i) => new Date(Date.now() - (results.equity_curve.length - i) * 24 * 60 * 60 * 1000).toISOString());
    
    const equityCurve = results.equity_curve;
    
    const equityTrace = {
        x: Array.from({length: equityCurve.length}, (_, i) => timestamps[Math.min(i, timestamps.length - 1)]),
        y: equityCurve,
        type: 'scatter',
        mode: 'lines',
        name: 'Equity Curve',
        line: { 
            color: '#27ae60', 
            width: 3 
        }
    };
    
    const layout = {
        title: 'Portfolio Equity Curve',
        height: 400,
        showlegend: false,
        xaxis: {
            title: 'Time',
            type: 'date',
            tickformat: '%H:%M\\n%m/%d'
        },
        yaxis: {
            title: 'Portfolio Value (USDT)'
        },
        hovermode: 'x unified'
    };
    
    if (typeof Plotly !== 'undefined') {
        Plotly.newPlot(chartContainer, [equityTrace], layout, { responsive: true });
    } else {
        chartContainer.innerHTML = `
            <div style="display:flex; align-items:center; justify-content:center; height:100%; text-align:center;">
                <div>
                    <h4>Equity Curve Not Available</h4>
                    <p>Please ensure Plotly.js is loaded in the HTML head.</p>
                </div>
            </div>
        `;
    }
}

// Initialize when DOM is loaded
if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initBacktesting);
    } else {
        initBacktesting();
    }
}

console.log('Backtesting interface initialized');