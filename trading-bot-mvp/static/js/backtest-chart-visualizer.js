/**
 * Chart Visualization for Backtesting Results
 * Shows equity curve and trade markers on price chart
 */

class BacktestChartVisualizer {
    constructor(containerId) {
        this.containerId = containerId;
        this.chart = null;
    }

    /**
     * Render backtesting results with equity curve and trade markers
     * @param {Object} results - Backtest results from API
     */
    render(results) {
        const { equity_curve, trades, price_data } = results;
        
        if (!price_data || !equity_curve || !trades) {
            console.error('Missing required data for chart visualization');
            return;
        }
        
        // Create chart layout with two panels: price chart and equity curve
        this.createDualChart(price_data, equity_curve, trades);
    }

    /**
     * Create dual chart with price and equity curve
     * @param {Object} priceData - Price data with timestamps, open, high, low, close, volume
     * @param {Array} equityCurve - Equity values over time
     * @param {Array} trades - Trading results
     */
    createDualChart(priceData, equityCurve, trades) {
        const timestamps = priceData.timestamps;
        const prices = priceData.close;
        const container = document.getElementById(this.containerId);

        // Clear previous chart
        container.innerHTML = '';
        
        // Create a wrapper div for the chart
        const chartDiv = document.createElement('div');
        chartDiv.id = 'backtest-chart';
        chartDiv.style.height = '700px';
        chartDiv.style.width = '100%';
        container.appendChild(chartDiv);

        // Initialize chart using Chart.js (assuming it's loaded on the page)
        const chartContainer = document.createElement('div');
        chartContainer.innerHTML = '<canvas id="combined-chart-canvas"></canvas>';
        chartDiv.appendChild(chartContainer);
        
        // Use plotly or a similar charting library to create an interactive chart with subplot-like behavior
        this.renderChart(timestamps, prices, equityCurve, trades);
    }

    /**
     * Render chart using available charting library
     */
    renderChart(timestamps, prices, equityCurve, trades) {
        const canvas = document.getElementById('combined-chart-canvas');
        if (!canvas) {
            console.error('Canvas element not found for chart rendering');
            return;
        }

        // Process trades to create markers
        const buyPoints = [];
        const sellPoints = [];

        trades.forEach(trade => {
            // Find the closest timestamp for the trade entry time
            const entryTime = new Date(trade.entry_time).toISOString();
            const exitTime = new Date(trade.exit_time).toISOString();
            
            // Find index of closest timestamp in our price data
            const entryIdx = this.findClosestTimestampIndex(entryTime, timestamps);
            const exitIdx = this.findClosestTimestampIndex(exitTime, timestamps);
            
            if (entryIdx !== -1) {
                const priceAtEntry = prices[entryIdx];
                buyPoints.push({
                    x: timestamps[entryIdx],
                    y: priceAtEntry,
                    type: trade.side || 'BUY',
                    time: new Date(entryTime).toLocaleString(),
                    price: priceAtEntry
                });
            }
            
            if (exitIdx !== -1) {
                const priceAtExit = prices[exitIdx];
                sellPoints.push({
                    x: timestamps[exitIdx],
                    y: priceAtExit,
                    type: 'EXIT', // Closing trade
                    time: new Date(exitTime).toLocaleString(),
                    price: priceAtExit
                });
            }
        });

        // Use Plotly if available
        if (typeof Plotly !== 'undefined') {
            this.renderWithPlotly(canvas, timestamps, prices, equityCurve, buyPoints, sellPoints);
        } 
        // Use Chart.js if available
        else if (typeof Chart !== 'undefined') {
            this.renderWithChartJS(canvas, timestamps, prices, equityCurve, buyPoints, sellPoints);
        }
        // Use HTML fallback if no chart library is available
        else {
            this.createFallbackHTMLChart(timestamps, prices, equityCurve, buyPoints, sellPoints);
        }
    }

    /**
     * Render with Plotly.js
     */
    renderWithPlotly(canvas, timestamps, prices, equityCurve, buyPoints, sellPoints) {
        // Create traces for the main price plot
        const priceTrace = {
            x: timestamps,
            y: prices,
            type: 'scatter',
            mode: 'lines',
            name: 'Price',
            line: { color: '#1f77b4', width: 1 }
        };

        // Create equity curve trace
        const equityTrace = {
            x: timestamps,
            y: equityCurve,
            type: 'scatter',
            mode: 'lines',
            name: 'Equity Curve',
            yaxis: 'y2',  // Use secondary y-axis
            line: { color: '#2ca02c', width: 2 }
        };

        // Process buy markers
        const buyMarkerX = buyPoints.map(point => point.x);
        const buyMarkerY = buyPoints.map(point => point.y);
        const buyText = buyPoints.map(point => `OPEN LONG<br>Price: $${point.price}<br>Time: ${point.time}`);
        
        const buyMarkers = {
            x: buyMarkerX,
            y: buyMarkerY,
            mode: 'markers',
            name: 'Open Long (Buy)',
            marker: {
                symbol: 'triangle-up',
                size: 12,
                color: 'green',
                line: { width: 1, color: 'black' }
            },
            text: buyText,
            hovertemplate: '%{text}<extra>OPEN</extra>',
            showlegend: true
        };

        // Process sell markers
        const sellMarkerX = sellPoints.map(point => point.x);
        const sellMarkerY = sellPoints.map(point => point.y);
        const sellText = sellPoints.map(point => `CLOSE POSITION<br>Price: $${point.price}<br>Time: ${point.time}`);
        
        const sellMarkers = {
            x: sellMarkerX,
            y: sellMarkerY,
            mode: 'markers',
            name: 'Close Position (Sell)',
            marker: {
                symbol: 'triangle-down',
                size: 12,
                color: 'red',
                line: { width: 1, color: 'black' }
            },
            text: sellText,
            hovertemplate: '%{text}<extra>CLOSE</extra>',
            showlegend: true
        };

        // Layout configuration
        const layout = {
            title: 'Backtest Results: Price Action and Equity Curve',
            height: 700,
            showlegend: true,
            xaxis: { 
                title: 'Time',
                rangeslider: { visible: true } // Add range slider for interactivity
            },
            yaxis: { 
                title: 'Price (USDT)',
                side: 'left'
            },
            yaxis2: {
                title: 'Portfolio Value',
                side: 'right',
                overlaying: 'y',
                position: 0.05
            },
            hovermode: 'x unified'
        };

        // Combine all traces
        const data = [priceTrace, equityTrace, buyMarkers, sellMarkers];

        // Render chart
        Plotly.newPlot(canvas, data, layout);
    }

    /**
     * Render with Chart.js as fallback
     */
    renderWithChartJS(timestamps, prices, equityCurve, trades) {
        const ctx = document.getElementById('combined-chart-canvas');
        if (!ctx) {
            console.error('Canvas element not found for Chart.js');
            return;
        }

        // Find buy/sell markers
        const buyPoints = [];
        const sellPoints = [];

        trades.forEach(trade => {
            const entryTime = new Date(trade.entry_time).toISOString();
            const exitTime = new Date(trade.exit_time).toISOString();
            
            const entryIdx = this.findClosestTimestampIndex(entryTime, timestamps);
            const exitIdx = this.findClosestTimestampIndex(exitTime, timestamps);
            
            if (entryIdx !== -1) {
                buyPoints.push({
                    x: timestamps[entryIdx],
                    y: prices[entryIdx],
                    title: `Buy: $${prices[entryIdx]}`
                });
            }
            
            if (exitIdx !== -1) {
                sellPoints.push({
                    x: timestamps[exitIdx],
                    y: prices[exitIdx],
                    title: `Sell: $${prices[exitIdx]}`
                });
            }
        });

        // We need Chart.js to be available to render
        if (typeof Chart !== 'undefined' && typeof Chart.Scatter !== 'undefined') {
            // Create scatter chart with price and markers
            // This is simplified for demonstration
            this.createSimpleChartJSChart(ctx, timestamps, prices, equityCurve, buyPoints, sellPoints);
        } else {
            // Show a simple representation
            this.createFallbackHTMLChart(timestamps, prices, equityCurve, buyPoints, sellPoints);
        }
    }

    /**
     * Simplified Chart.js chart
     */
    createSimpleChartJSChart(ctx, timestamps, prices, equityCurve, buyPoints, sellPoints) {
        const priceDataset = {
            label: 'Price',
            data: timestamps.map((t, i) => ({x: t, y: prices[i]})),
            borderColor: 'blue',
            backgroundColor: 'transparent',
            borderWidth: 1,
            pointRadius: 0
        };

        const equityDataset = {
            label: 'Equity Curve',
            data: timestamps.map((t, i) => ({x: t, y: equityCurve[i]})),
            borderColor: 'green',
            backgroundColor: 'transparent',
            borderWidth: 2,
            yAxisID: 'y1'
        };

        // Create datasets for markers
        const buyMarkers = {
            label: 'Buys (Long/Open)',
            data: buyPoints.map(p => ({x: p.x, y: p.y})),
            pointStyle: 'triangle',
            pointRadius: 8,
            pointBackgroundColor: 'green',
            pointBorderColor: 'black',
            pointBorderWidth: 1
        };

        const sellMarkers = {
            label: 'Sells (Short/Close)',
            data: sellPoints.map(p => ({x: p.x, y: p.y})),
            pointStyle: 'triangle',
            pointRotation: 180, // Point down
            pointRadius: 8,
            pointBackgroundColor: 'red',
            pointBorderColor: 'black',
            pointBorderWidth: 1
        };

        const config = {
            type: 'scatter',
            data: {
                datasets: [priceDataset, equityDataset, buyMarkers, sellMarkers]
            },
            options: {
                responsive: true,
                scales: {
                    x: {
                        type: 'time',
                        time: {
                            unit: 'hour'
                        },
                        title: {
                            display: true,
                            text: 'Time'
                        }
                    },
                    y: {
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Price'
                        }
                    },
                    y1: {
                        position: 'right',
                        grid: {
                            drawOnChartArea: false
                        },
                        title: {
                            display: true,
                            text: 'Equity'
                        }
                    }
                },
                plugins: {
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    },
                    legend: {
                        position: 'top',
                    }
                }
            }
        };

        new Chart(ctx, config);
    }

    /**
     * Fallback HTML-based chart if no charting library is available
     */
    createFallbackHTMLChart(timestamps, prices, equityCurve, buyPoints, sellPoints) {
        const container = document.getElementById(this.containerId);
        container.innerHTML = `
            <div>
                <h3>Backtest Results</h3>
                <p>Price Chart:</p>
                <div id="price-chart-data" style="background:#f9f9f9; padding:10px; border:1px solid #ccc;">
                    Showing ${prices.length} price data points<br>
                    Min Price: $${Math.min(...prices).toFixed(2)}<br>
                    Max Price: $${Math.max(...prices).toFixed(2)}<br>
                    Trades executed: ${buyPoints.length + sellPoints.length}
                </div>
                
                <p>Equity Curve:</p>
                <div id="equity-chart-data" style="background:#f0f9f0; padding:10px; border:1px solid #ccc;">
                    Min Value: $${Math.min(...equityCurve).toFixed(2)}<br>
                    Max Value: $${Math.max(...equityCurve).toFixed(2)}<br>
                    Final Value: $${equityCurve[equityCurve.length - 1].toFixed(2)}
                </div>
                
                <p>Trade Markers:</p>
                <div id="trade-markers" style="background:#f9f0f0; padding:10px; border:1px solid #ccc;">
                    <strong>Buy Signals:</strong> ${buyPoints.length} events<br>
                    <strong>Sell Signals:</strong> ${sellPoints.length} events<br>
                </div>
                
                <div style="margin-top: 20px; font-style: italic; color: #666;">
                    Note: For full visualization, please ensure Chart.js or Plotly is loaded.
                </div>
            </div>
        `;
    }

    /**
     * Find the closest timestamp index in the provided array
     * @param {string} targetTime - Target timestamp to find
     * @param {Array} timestamps - Array of timestamps to search in
     * @returns {number} Index of closest timestamp or -1 if not found
     */
    findClosestTimestampIndex(targetTime, timestamps) {
        const targetDate = new Date(targetTime);
        let closestDiff = Infinity;
        let closestIndex = -1;

        for (let i = 0; i < timestamps.length; i++) {
            const currentTimestamp = new Date(timestamps[i]);
            const diff = Math.abs(targetDate - currentTimestamp);

            if (diff < closestDiff) {
                closestDiff = diff;
                closestIndex = i;
            }
        }

        return closestIndex;
    }

    /**
     * Add event listener for zoom/pan if chart library supports it
     */
    addInteractivity() {
        if (this.chart && typeof this.chart.on === 'function') {
            // Add zoom/pan event listeners
            this.chart.on('zoom', (e) => {
                console.log('Chart zoomed:', e);
            });
        }
    }
}

// Export for module systems or attach to global window object
if (typeof module !== 'undefined' && module.exports) {
    module.exports = BacktestChartVisualizer;
} else if (typeof window !== 'undefined') {
    window.BacktestChartVisualizer = BacktestChartVisualizer;
}