import pytest
from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

class TestChartVisualizationTDD:
    """Test chart visualization functionality following TDD approach"""
    
    def test_backtest_api_returns_equity_curve_with_proper_length(self):
        """Test that backtest API returns equity curve data with proper length for charting"""
        # Use the same test approach as previous successful test
        # Create a test strategy that will generate trades
        strategy_data = {
            'name': 'ChartTestStrategy', 
            'description': 'Strategy for chart testing',
            'code': '''import pandas as pd
import numpy as np
from app.strategies.base import BaseStrategy

class ChartTestStrategy(BaseStrategy):
    def __init__(self, params=None):
        super().__init__("ChartTestStrategy", params or {"lookback": 5, "risk_pct": 0.02})
    
    def check_signal(self, df):
        # Create signals more frequently for testing
        if len(df) >= 6:
            if len(df) % 15 == 0:
                return 'BUY'
            elif len(df) % 15 == 7:
                return 'SHORT'
        return None
    
    def get_position_size(self, balance, atr, entry_price=None):
        # Use conservative position sizing
        risk_amount = balance * self.params.get('risk_pct', 0.01)
        price = entry_price or atr * 100  # Use atr*100 as a default price if no entry_price
        if price <= 0: price = 10000
        return risk_amount / price
        
    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        if is_long:
            stop_loss = entry_price - (2 * atr)
            take_profit = entry_price + (3 * atr)
        else:
            stop_loss = entry_price + (2 * atr)
            take_profit = entry_price - (3 * atr)
        return stop_loss, take_profit
''',
            'params': {}
        }
        
        # Create the strategy
        response = client.post('/api/strategies/', json=strategy_data)
        assert response.status_code == 201
        strategy_id = response.json()['id']
        
        # Run backtest
        backtest_data = {
            'strategy_id': strategy_id,
            'symbol': 'BTC/USDT', 
            'start_date': '2023-01-01T00:00:00',
            'end_date': '2023-01-02T00:00:00',
            'initial_capital': 10000
        }
        
        response = client.post('/api/backtest/', json=backtest_data)
        assert response.status_code == 200
        
        result = response.json()
        
        # Check equity curve structure for charting
        equity_curve = result.get('equity_curve', [])
        price_data = result.get('price_data', {})
        
        print(f"Equity curve length: {len(equity_curve)}")
        print(f"Price data points: {len(price_data.get('timestamps', []))}")
        print(f"Number of trades: {len(result.get('trades', []))}")
        
        # The equity curve should have one value per time period for charting
        assert len(equity_curve) > 0, "Equity curve should not be empty for charting"
        assert isinstance(equity_curve, list), "Equity curve should be a list for charting"
        assert result.get('final_balance') is not None, "Final balance should be present"
        
        # Price data should exist for charting
        assert price_data is not None, "Price data should be available for charting"
        assert len(price_data.get('timestamps', [])) > 0, "Should have timestamps for x-axis"
        assert len(price_data.get('close', [])) > 0, "Should have closing prices for main chart"
        
        # Trades should contain necessary information for trade markers
        trades = result.get('trades', [])
        for i, trade in enumerate(trades[:3]):  # Check first 3 trades
            assert 'entry_time' in trade, f"Trade {i} missing entry_time for chart markers"
            assert 'entry_price' in trade, f"Trade {i} missing entry_price for chart markers"
            assert 'exit_time' in trade, f"Trade {i} missing exit_time for chart markers"
            assert 'exit_price' in trade, f"Trade {i} missing exit_price for chart markers"
            assert 'side' in trade, f"Trade {i} missing side for marker colors"
        
        print("✅ All chart data is properly structured for visualization!")
    
    def test_api_returns_chart_ready_data_format(self):
        """Test that API returns data in format ready for charting libraries"""
        # Create test strategy
        strategy_data = {
            'name': 'ChartDataTest',
            'description': 'Strategy for chart data format test',
            'code': '''import pandas as pd
from app.strategies.base import BaseStrategy

class ChartDataTest(BaseStrategy):
    def __init__(self, params=None):
        super().__init__("ChartDataTest", params or {"lookback": 3, "risk_pct": 0.01})
    
    def check_signal(self, df):
        if len(df) >= 4 and len(df) % 8 == 0:
            return 'BUY'
        return None
    
    def get_position_size(self, balance, atr, entry_price=None):
        risk_amount = balance * self.params.get('risk_pct', 0.01)
        price = entry_price or 30000  # Use default price
        return risk_amount / price if price > 0 else 0.001
        
    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        if is_long:
            stop_loss = entry_price - (2 * atr)
            take_profit = entry_price + (3 * atr)
        else:
            stop_loss = entry_price + (2 * atr)
            take_profit = entry_price - (3 * atr)
        return stop_loss, take_profit
''',
            'params': {}
        }
        
        # Create strategy
        resp = client.post('/api/strategies/', json=strategy_data)
        assert resp.status_code == 201
        strategy_id = resp.json()['id']
        
        # Run backtest
        bt_data = {
            'strategy_id': strategy_id,
            'symbol': 'BTC/USDT',
            'start_date': '2023-01-01T00:00:00',
            'end_date': '2023-01-02T00:00:00',
            'initial_capital': 10000
        }
        
        response = client.post('/api/backtest/', json=bt_data)
        assert response.status_code == 200
        
        result = response.json()
        
        # Verify the data structure is ready for charting
        chart_ready_data = {
            'time_series': {
                'timestamps': result['price_data']['timestamps'],
                'price': result['price_data']['close'],
                'equity': result['equity_curve']
            },
            'trade_markers': [
                {
                    'time': trade['entry_time'],
                    'price': trade['entry_price'], 
                    'type': trade['side'],
                    'quantity': trade['quantity']
                }
                for trade in result['trades']
            ]
        }
        
        # Verify all necessary fields exist for chart rendering
        assert len(chart_ready_data['time_series']['timestamps']) == len(chart_ready_data['time_series']['price'])
        assert len(chart_ready_data['time_series']['timestamps']) == len(result['equity_curve'])
        assert len(chart_ready_data['trade_markers']) == len(result['trades'])
        
        print("✅ Data is properly formatted for chart visualization!")
        print(f"   - {len(chart_ready_data['time_series']['timestamps'])} time series data points")
        print(f"   - {len(chart_ready_data['trade_markers'])} trade markers")
        print(f"   - Timestamps aligned between price and equity data")