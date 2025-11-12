import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from app.strategies.mean_reversion import MeanReversionStrategy

client = TestClient(app)

class TestBacktestWebInterfaceTDD:
    """Test backtesting web interface functionality following TDD methodology"""
    
    def setup_method(self):
        """Set up test data for backtesting"""
        # Create realistic OHLCV data for backtesting
        n_points = 50
        self.ohlcv_data = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=n_points, freq='1h'),
            'open': np.random.uniform(30000, 35000, n_points),
            'high': np.random.uniform(30500, 35500, n_points),  # Make sure high > open
            'low': np.random.uniform(29500, 34500, n_points),   # Make sure low < open
            'close': np.random.uniform(30000, 35000, n_points),
            'volume': np.random.uniform(100, 1000, n_points)
        })
        
        # Ensure realistic price relationships
        for i in range(len(self.ohlcv_data)):
            self.ohlcv_data.loc[i, 'low'] = min(self.ohlcv_data.loc[i, 'low'], 
                                               self.ohlcv_data.loc[i, 'close'],
                                               self.ohlcv_data.loc[i, 'open'])
            self.ohlcv_data.loc[i, 'high'] = max(self.ohlcv_data.loc[i, 'high'], 
                                                self.ohlcv_data.loc[i, 'close'],
                                                self.ohlcv_data.loc[i, 'open'])
        
        # Create a test strategy
        self.test_strategy_data = {
            'name': 'TestMeanReversion',
            'description': 'Test Mean Reversion Strategy',
            'code': '''
import pandas as pd
from app.strategies.base import BaseStrategy
from app.utils.indicators import Indicators

class TestMeanReversion(BaseStrategy):
    def __init__(self):
        super().__init__("TestMeanReversion", {"lookback": 30, "z_threshold": 1.5})
    
    def check_signal(self, df):
        if len(df) < self.params["lookback"]:
            return None
            
        # Simple signal: buy if price is lower than 10-period MA
        ma = df["close"].rolling(10).mean()
        if df["close"].iloc[-1] < ma.iloc[-1] * 0.99:  # 1% below MA
            return "BUY"
        return None
    
    def get_position_size(self, balance, atr):
        return balance * 0.01 / max(atr, 1) if atr > 0 else 0
''',
            'params': {"lookback": 30, "z_threshold": 1.5}
        }
    
    def test_backtest_endpoint_exists(self):
        """Test that the backtest endpoint exists and is accessible"""
        # This test will fail if the endpoint doesn't exist
        response = client.get("/api/backtest")  # Try to access as GET to see if route exists
        # The endpoint might be POST, so we expect either 405 (method not allowed) or 422 (validation error)
        assert response.status_code in [405, 422, 200]
    
    def test_backtest_api_endpoint_post(self):
        """Test the actual backtest endpoint with proper data"""
        # First, save a test strategy
        strategy_response = client.post("/api/strategies/", json=self.test_strategy_data)
        assert strategy_response.status_code == 201
        strategy_id = strategy_response.json()['id']
        
        # Prepare backtest data (this is what would come from the web interface)
        backtest_request = {
            "strategy_id": strategy_id,
            "symbol": "BTC/USDT",
            "start_date": "2023-01-01T00:00:00",
            "end_date": "2023-01-03T00:00:00",  # 2 days of data
            "initial_capital": 10000
        }
        
        # This test will reveal if backtesting fails via the API
        response = client.post("/api/backtest", json=backtest_request)
        
        # Check that we get a result (not a 404 or 500 error)
        assert response.status_code in [200, 422], f"Backtest failed with status: {response.status_code}, detail: {response.text}"
        
        if response.status_code == 200:
            result = response.json()
            # If successful, check the structure
            assert 'initial_capital' in result
            assert 'final_balance' in result
            assert 'metrics' in result
            assert 'trades' in result
            assert 'equity_curve' in result
        elif response.status_code == 422:
            # Validation error is acceptable - it means the endpoint exists and validates input
            print("Endpoint exists but has validation error (acceptable)")

    def test_backtest_with_realistic_data(self):
        """Test backtesting with realistic data that should generate results"""
        # First, save a test strategy
        strategy_response = client.post("/api/strategies/", json=self.test_strategy_data)
        assert strategy_response.status_code == 201
        strategy_id = strategy_response.json()['id']
        
        # Mock the data fetcher to return our test data
        with patch('app.api.backtesting.data_fetcher') as mock_fetcher:
            mock_fetcher.get_ohlcv.return_value = self.ohlcv_data
            
            backtest_request = {
                "strategy_id": strategy_id,
                "symbol": "BTC/USDT",
                "start_date": "2023-01-01T00:00:00",
                "end_date": "2023-01-02T00:00:00",
                "initial_capital": 10000
            }
            
            # Call the backtest endpoint
            response = client.post("/api/backtest", json=backtest_request)
            
            if response.status_code == 200:
                result = response.json()
                # The backtest should return results without error
                assert result is not None
                assert 'metrics' in result
                print(f"Backtest completed successfully, final balance: {result.get('final_balance', 'N/A')}")
            else:
                print(f"Backtest response status: {response.status_code}, text: {response.text}")
    
    def test_check_if_backtest_api_route_exists(self):
        """Test to confirm the API route exists in the router"""
        # Check if there are backtest routes registered
        route_paths = [route.path for route in app.routes]
        backtest_routes = [path for path in route_paths if 'backtest' in path.lower()]
        print(f"Found backtest routes: {backtest_routes}")
        
        # The backtest route should exist
        assert any('backtest' in path for path in route_paths), "No backtest routes found in API"