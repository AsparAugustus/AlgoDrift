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