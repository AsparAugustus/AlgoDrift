import pytest
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
import requests

class TestHyperliquid422ErrorTDD:
    """TDD test to reproduce and fix the 422 error in Hyperliquid testnet orders"""
    
    def test_place_order_returns_422_error_reproduction(self):
        """Test that reproduces the 422 error when placing testnet orders"""
        api = HyperliquidAPI(
            account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
            private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
            testnet=True
        )
        
        # This should fail with 422 error based on the reported issue
        with pytest.raises(requests.exceptions.HTTPError) as exc_info:
            result = api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.001,
                order_type="limit",
                price=40000.0
            )
        
        # Verify it's a 422 error
        assert "422" in str(exc_info.value)