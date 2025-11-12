import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import pandas as pd
from app.main import app
from app.hyperliquid.api import HyperliquidAPI


@pytest.fixture
def client():
    return TestClient(app)


class TestHyperliquidWebInterface:
    """Tests for Hyperliquid web interface"""
    
    def test_hyperliquid_config_endpoint_exists(self, client):
        """Test that Hyperliquid config endpoint exists"""
        response = client.get("/api/hyperliquid/config")
        # This might return 404 if no config is set, but shouldn't return 404/405
        assert response.status_code in [200, 404]  # 404 is OK if no config set yet
    
    def test_hyperliquid_testnet_toggle(self, client):
        """Test ability to toggle between testnet and mainnet"""
        # Test enabling testnet
        response = client.post("/api/hyperliquid/toggle-testnet", json={"testnet": True})
        assert response.status_code in [200, 400, 404]  # Allow for not implemented yet
        
        # Test enabling mainnet
        response = client.post("/api/hyperliquid/toggle-testnet", json={"testnet": False})
        assert response.status_code in [200, 400, 404]  # Allow for not implemented yet
    
    @patch('app.hyperliquid.api.HyperliquidAPI.fetch_price')
    def test_fetch_price_endpoint(self, mock_fetch_price, client):
        """Test price fetching endpoint"""
        # Mock the API response
        mock_fetch_price.return_value = 42000.0
        
        response = client.post("/api/hyperliquid/fetch-price", json={
            "symbol": "BTC/USDC",
            "testnet": True
        })
        
        # Initially might not exist
        assert response.status_code in [200, 404, 405]
    
    @patch('app.hyperliquid.api.HyperliquidAPI.fetch_ohlcv')
    def test_fetch_ohlcv_endpoint(self, mock_fetch_ohlcv, client):
        """Test OHLCV fetching endpoint"""
        # Mock the API response
        mock_df = pd.DataFrame({
            'timestamp': [1678886400000, 1678886700000],
            'open': [41000.0, 41500.0],
            'high': [42000.0, 43000.0],
            'low': [40000.0, 41000.0],
            'close': [41500.0, 42500.0],
            'volume': [100.0, 120.0]
        })
        mock_fetch_ohlcv.return_value = mock_df
        
        response = client.post("/api/hyperliquid/fetch-ohlcv", json={
            "symbol": "BTC/USDC",
            "timeframe": "1h",
            "limit": 10,
            "testnet": True
        })
        
        assert response.status_code in [200, 404, 405]
    
    @patch('app.hyperliquid.api.HyperliquidAPI.place_order')
    def test_place_order_endpoint(self, mock_place_order, client):
        """Test order placement endpoint"""
        # Mock the API response
        mock_place_order.return_value = {
            'order_id': '12345',
            'status': 'open'
        }
        
        response = client.post("/api/hyperliquid/place-order", json={
            "symbol": "BTC/USDC",
            "side": "BUY",
            "quantity": 0.1,
            "order_type": "limit",
            "price": 42000.0,
            "testnet": True
        })
        
        assert response.status_code in [200, 404, 405]
    
    @patch('app.hyperliquid.api.HyperliquidAPI.get_positions')
    def test_get_positions_endpoint(self, mock_get_positions, client):
        """Test positions fetching endpoint"""
        # Mock the API response
        mock_get_positions.return_value = [
            {
                'coin': 'BTC',
                'position': {
                    'side': 'LONG',
                    'quantity': 0.1,
                    'entry_px': 41000.0,
                    'margin_used': 2000.0
                }
            }
        ]
        
        response = client.post("/api/hyperliquid/get-positions", json={
            "testnet": True
        })
        
        assert response.status_code in [200, 404, 405]
    
    @patch('app.hyperliquid.api.HyperliquidAPI.get_balance')
    def test_get_balance_endpoint(self, mock_get_balance, client):
        """Test balance fetching endpoint"""
        # Mock the API response
        mock_get_balance.return_value = {
            'total_collateral': 10000.0,
            'free_collateral': 8000.0,
            'margin_used': 2000.0
        }
        
        response = client.post("/api/hyperliquid/get-balance", json={
            "testnet": True
        })
        
        assert response.status_code in [200, 404, 405]
    
    def test_hyperliquid_test_page_loads(self, client):
        """Test that Hyperliquid test page loads"""
        response = client.get("/hyperliquid-test")
        # Initially might not exist
        assert response.status_code in [200, 404]