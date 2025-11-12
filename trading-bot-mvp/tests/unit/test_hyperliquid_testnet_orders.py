import pytest
from unittest.mock import Mock, MagicMock, patch
from app.hyperliquid.api import HyperliquidAPI


class TestHyperliquidAPITestnetOrderPlacement:
    """Tests for Hyperliquid API order placement on testnet with proper signing"""

    def setup_method(self):
        """Setup test fixtures before each test method"""
        self.api = HyperliquidAPI(
            account_address="0x75e84382425e2c5e7AB9446A7a4FCe3e9C37e7D2",
            private_key="0xd8dc82972319c9b3e02e9514b0ff4af35c8427dece284ff8313db5eb28e2e655",
            testnet=True
        )

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    @patch('app.hyperliquid.api.HyperliquidAPI._sign_action')
    def test_place_order_success_with_signing(self, mock_sign_action, mock_make_request):
        """Test successful order placement with proper signing"""
        # Mock the signing function to return a mock signature
        mock_sign_action.return_value = {
            "signature": "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef",
            "timestamp": 1678886400000
        }
        
        # Mock response
        mock_make_request.return_value = {
            "status": "success",
            "response": {
                "type": "order",
                "data": {
                    "statuses": [{"status": "ok", "resting": {"oid": 12345}}]
                }
            }
        }

        order_result = self.api.place_order(
            symbol="BTC/USDC",
            side="BUY",
            quantity=0.1,
            order_type="limit",
            price=42000.0
        )

        # Assert successful response
        assert order_result["status"] == "success"
        # Verify that the signing function was called
        mock_sign_action.assert_called()
        
    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_place_order_payload_structure(self, mock_make_request):
        """Test that order payload has the correct structure required by Hyperliquid API"""
        # Mock the signature to bypass signing for this test
        with patch.object(self.api, '_sign_action') as mock_sign:
            mock_sign.return_value = {
                "signature": "0xtest_signature",
                "timestamp": 1678886400000
            }
            
            mock_make_request.return_value = {
                "status": "success",
                "response": {
                    "type": "order",
                    "data": {
                        "statuses": [{"status": "ok", "resting": {"oid": 12345}}]
                    }
                }
            }

            self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.1,
                order_type="limit",
                price=42000.0
            )
            
            # Verify the call was made with the expected parameters
            call_args = mock_make_request.call_args
            assert call_args is not None
            assert call_args[0][0] == "POST"  # method
            assert call_args[0][1] == "/exchange"  # endpoint
            payload = call_args[1]['data'] if 'data' in call_args[1] else call_args[0][2]
            
            # Check that the payload has the required fields for Hyperliquid
            assert 'action' in payload
            assert 'nonce' in payload
            assert 'signature' in payload
            # According to payload.txt, 'account' is NOT a top-level field in the request
            # asset mapping should be inside the action/orders

    def test_place_order_validation(self):
        """Test order parameter validation"""
        with pytest.raises(ValueError, match="Invalid side"):
            self.api.place_order(
                symbol="BTC/USDC",
                side="INVALID",
                quantity=0.1,
                price=42000.0
            )

        with pytest.raises(ValueError, match="Price is required"):
            self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.1,
                order_type="limit",
                price=None
            )

        with pytest.raises(ValueError, match="Quantity must be positive"):
            self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0,
                price=42000.0
            )