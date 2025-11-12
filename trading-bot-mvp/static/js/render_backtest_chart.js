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
        chartContainer.innerHTML = '<p>No chart data available for visualization.</p>';
        return;
    }

    // Extract data from results
    const timestamps = results.price_data.timestamps || 
                       results.price_data.timestamp || 
                       results.price_data.time || 
                       Array.from({length: results.equity_curve.length}, (_, i) => new Date(Date.now() - (results.equity_curve.length - i) * 60 * 60 * 1000).toISOString()); // Fallback: hourly timestamps ending now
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

    // Process trades to create market markers if trades exist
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
            const priceAtEntry = prices[entryIdx];
            buyTrades.x.push(timestamps[entryIdx]);
            buyTrades.y.push(priceAtEntry);
            buyTrades.text.push(`OPEN LONG<br>Price: $${priceAtEntry.toFixed(2)}<br>Time: ${entryTime.toLocaleString()}`);
        }
        
        // Add exit markers if available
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
                const priceAtExit = prices[exitIdx];
                sellTrades.x.push(timestamps[exitIdx]);
                sellTrades.y.push(priceAtExit);
                sellTrades.text.push(`CLOSE POS<br>Price: $${priceAtExit.toFixed(2)}<br>Time: ${exitTime.toLocaleString()}`);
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
}