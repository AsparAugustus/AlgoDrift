import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.config import Config

client = TestClient(app)

class TestHyperliquidWebInterface:
    """Tests for web interface API calls to Hyperliquid"""
    
    @patch('app.hyperliquid.api.HyperliquidAPI._sign_action')
    def test_place_order_via_web_api(self, mock_sign_action):
        """Test placing order via web API endpoint simulating the web interface"""
        # Mock the signature to return a proper signature
        mock_sign_action.return_value = {
            "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348",
            "timestamp": 1234567890
        }
        
        # Mock the _make_request to return a successful response
        with patch('app.hyperliquid.api.HyperliquidAPI._make_request') as mock_make_request:
            mock_make_request.return_value = {
                "response": {
                    "type": "order",
                    "data": {
                        "statuses": [{"status": "ok", "resting": {"oid": 123456}}]
                    }
                }
            }
            
            # Call the web API endpoint
            response = client.post("/api/hyperliquid/place-order", json={
                "symbol": "BTC/USDC",
                "side": "BUY",
                "quantity": 0.001,
                "order_type": "limit",
                "price": 40000.0,
                "testnet": True
            })
            
            # Should be successful
            assert response.status_code == 200
            data = response.json()
            assert "order_result" in data
            assert data["testnet"] is True
            mock_sign_action.assert_called_once()
            mock_make_request.assert_called_once()
    
    @patch('app.api.hyperliquid.get_hyperliquid_api')
    def test_place_order_validation_via_web_api(self, mock_get_api):
        """Test validation on web API endpoint"""
        # Mock the API to avoid real calls
        mock_api = MagicMock()
        mock_get_api.return_value = mock_api
        
        # Since the side "INVALID" should be caught by validation before any API calls,
        # we expect a 422 or 400 validation error
        response = client.post("/api/hyperliquid/place-order", json={
            "symbol": "BTC/USDC",
            "side": "INVALID",  # Invalid side to trigger validation error
            "quantity": 0.001,
            "testnet": True
        })
        
        # Should return validation error (400) because "INVALID" is not valid
        assert response.status_code in [400, 422]