import pytest
import pandas as pd
from unittest.mock import Mock, MagicMock, patch
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


class TestHyperliquidAPI:
    """Tests for Hyperliquid API wrapper"""

    def setup_method(self):
        """Setup test fixtures before each test method"""
        # Use a valid private key format for testing (without actually signing real requests)
        self.api = HyperliquidAPI(
            account_address="0x75e84382425e2c5e7AB9446A7a4FCe3e9C37e7D2",
            private_key="0x0000000000000000000000000000000000000000000000000000000000000001",  # Minimal valid private key for testing
            testnet=True
        )

    def test_initialization(self):
        """Test API initialization"""
        assert self.api.account_address == "0x75e84382425e2c5e7AB9446A7a4FCe3e9C37e7D2"
        assert self.api.private_key == "0x0000000000000000000000000000000000000000000000000000000000000001"
        assert self.api.testnet is True
        assert self.api.base_url == "https://api.hyperliquid-testnet.xyz"

    def test_testnet_initialization(self):
        """Test API initialization with testnet=False"""
        api = HyperliquidAPI(
            account_address="0x75e84382425e2c5e7AB9446A7a4FCe3e9C37e7D2",
            private_key="0x0000000000000000000000000000000000000000000000000000000000000001",
            testnet=False
        )
        assert api.base_url == "https://api.hyperliquid.xyz"

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_fetch_price_success(self, mock_make_request):
        """Test successful price fetching"""
        # Mock response - allMids returns a dict with coin prices
        mock_make_request.return_value = {
            "BTC": "42000.0"
        }

        price = self.api.fetch_price("BTC/USDC")

        assert price == 42000.0
        mock_make_request.assert_called()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_fetch_price_with_error(self, mock_make_request):
        """Test price fetching with API error"""
        # Mock error response
        mock_make_request.side_effect = Exception("API Error")

        with pytest.raises(Exception):
            self.api.fetch_price("BTC/USDC")

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_place_order_success(self, mock_make_request):
        """Test successful order placement"""
        # Mock response
        mock_make_request.return_value = {
            "status": "success",
            "order": {
                "order_id": "12345",
                "status": "open"
            }
        }

        order_result = self.api.place_order(
            symbol="BTC/USDC",
            side="BUY",
            quantity=0.1,
            order_type="limit",
            price=42000.0
        )

        assert order_result["status"] == "success"
        assert order_result["order"]["order_id"] == "12345"
        mock_make_request.assert_called_once()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_place_market_order(self, mock_make_request):
        """Test market order placement"""
        # Mock response
        mock_make_request.return_value = {
            "status": "success",
            "order": {
                "order_id": "67890",
                "status": "filled"
            }
        }

        order_result = self.api.place_order(
            symbol="BTC/USDC",
            side="BUY",
            quantity=0.1,
            order_type="market"
        )

        assert order_result["status"] == "success"
        mock_make_request.assert_called_once()

    def test_place_order_invalid_params(self):
        """Test order placement with invalid parameters"""
        with pytest.raises(ValueError):
            self.api.place_order(
                symbol="INVALID",
                side="INVALID",
                quantity=-1,
                price=-1
            )

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_cancel_order(self, mock_make_request):
        """Test order cancellation"""
        # Mock response
        mock_make_request.return_value = {
            "status": "success",
            "cancelled_order_id": "12345"
        }

        result = self.api.cancel_order("12345", "BTC/USDC")

        assert result["status"] == "success"
        assert result["cancelled_order_id"] == "12345"
        mock_make_request.assert_called_once()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_get_positions(self, mock_make_request):
        """Test fetching positions"""
        # Mock response with correct structure for clearinghouseState
        mock_make_request.return_value = {
            "assetPositions": [
                {
                    "coin": "BTC",
                    "position": {
                        "side": "LONG",
                        "szi": "0.1",
                        "entryPx": "41000.0",
                        "marginUsed": "100.0"
                    }
                }
            ],
            "marginSummary": {
                "accountValue": "10000.0",
                "freeCollateral": "8000.0",
                "marginUsed": "2000.0"
            }
        }

        positions = self.api.get_positions()

        assert len(positions) == 1
        assert positions[0]["coin"] == "BTC"
        assert positions[0]["position"]["side"] == "LONG"
        mock_make_request.assert_called_once()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_get_open_orders(self, mock_make_request):
        """Test fetching open orders"""
        # Mock response
        mock_make_request.return_value = [
            {
                "oid": "12345",
                "coin": "BTC",
                "side": "B",
                "limitPx": "42000.0",
                "sz": "0.1",
                "timestamp": 1678886400000
            }
        ]

        orders = self.api.get_open_orders("BTC/USDC")

        assert len(orders) == 1
        assert orders[0]["order_id"] == "12345"
        mock_make_request.assert_called_once()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_fetch_ohlcv_success(self, mock_make_request):
        """Test successful OHLCV data fetching"""
        # Mock response
        mock_make_request.return_value = [
            [1678886400000, "41000.0", "42000.0", "40000.0", "41500.0", "100.0"],
            [1678886700000, "41500.0", "43000.0", "41000.0", "42500.0", "120.0"]
        ]

        df = self.api.fetch_ohlcv("BTC/USDC", timeframe="1m", limit=2)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        mock_make_request.assert_called_once()

    @patch('app.hyperliquid.api.HyperliquidAPI._make_request')
    def test_fetch_ohlcv_with_validation(self, mock_make_request):
        """Test OHLCV data validation"""
        # Mock response with valid data
        mock_make_request.return_value = [
            [1678886400000, "41000.0", "42000.0", "40000.0", "41500.0", "100.0"]
        ]

        df = self.api.fetch_ohlcv("BTC/USDC", timeframe="1m", limit=1)

        # Validate the OHLCV data
        assert df.iloc[0]['high'] >= df.iloc[0]['low']
        assert df.iloc[0]['high'] >= max(df.iloc[0]['open'], df.iloc[0]['close'])
        assert df.iloc[0]['low'] <= min(df.iloc[0]['open'], df.iloc[0]['close'])