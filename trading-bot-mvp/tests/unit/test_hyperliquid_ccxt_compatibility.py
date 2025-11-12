import pytest
import pandas as pd
from unittest.mock import Mock, patch
from app.hyperliquid.compatibility import HyperliquidCCXTAdapter


class TestHyperliquidCCXTCompatibility:
    """Tests for CCXT compatibility layer"""

    def setup_method(self):
        """Setup test fixtures before each test method"""
        self.adapter = HyperliquidCCXTAdapter(
            account_address="0xtest_address",
            private_key="0xtest_private_key",
            testnet=True
        )

    @patch('app.hyperliquid.api.HyperliquidAPI.fetch_ohlcv')
    def test_fetch_ohlcv_compatibility(self, mock_fetch_ohlcv):
        """Test OHLCV fetching using CCXT-compatible interface"""
        # Mock the Hyperliquid API response
        mock_df = pd.DataFrame({
            'timestamp': [1678886400000, 1678886700000],
            'open': [41000.0, 41500.0],
            'high': [42000.0, 43000.0],
            'low': [40000.0, 41000.0],
            'close': [41500.0, 42500.0],
            'volume': [100.0, 120.0]
        })
        mock_fetch_ohlcv.return_value = mock_df

        result = self.adapter.fetch_ohlcv("BTC/USDC", "1m", 2)

        assert len(result) == 2
        assert result[0] == [1678886400000, 41000.0, 42000.0, 40000.0, 41500.0, 100.0]
        assert result[1] == [1678886700000, 41500.0, 43000.0, 41000.0, 42500.0, 120.0]

    @patch('app.hyperliquid.api.HyperliquidAPI.place_order')
    def test_create_order_compatibility(self, mock_place_order):
        """Test order creation using CCXT-compatible interface"""
        mock_place_order.return_value = {
            'order_id': '12345',
            'timestamp': 1678886400000,
            'status': 'open'
        }

        result = self.adapter.create_order(
            symbol="BTC/USDC",
            order_type="limit",
            side="buy",
            amount=0.1,
            price=42000.0
        )

        assert result['id'] == '12345'
        assert result['symbol'] == 'BTC/USDC'
        assert result['side'] == 'BUY'
        assert result['amount'] == 0.1
        assert result['price'] == 42000.0

    @patch('app.hyperliquid.api.HyperliquidAPI.get_balance')
    def test_fetch_balance_compatibility(self, mock_get_balance):
        """Test balance fetching using CCXT-compatible interface"""
        mock_get_balance.return_value = {
            'total_collateral': 10000.0,
            'free_collateral': 8000.0,
            'margin_used': 2000.0
        }

        result = self.adapter.fetch_balance()

        assert result['total']['USDC'] == 10000.0
        assert result['free']['USDC'] == 8000.0
        assert result['used']['USDC'] == 2000.0

    @patch('app.hyperliquid.api.HyperliquidAPI.get_open_orders')
    def test_fetch_open_orders_compatibility(self, mock_get_open_orders):
        """Test open orders fetching using CCXT-compatible interface"""
        mock_get_open_orders.return_value = [
            {
                'order_id': '12345',
                'side': 'BUY',
                'sz': 0.1,
                'limit_px': 42000.0,
                'timestamp': 1678886400000
            }
        ]

        result = self.adapter.fetch_open_orders("BTC/USDC")

        assert len(result) == 1
        assert result[0]['id'] == '12345'
        assert result[0]['side'] == 'BUY'
        assert result[0]['amount'] == 0.1
        assert result[0]['price'] == 42000.0

    @patch('app.hyperliquid.api.HyperliquidAPI.get_positions')
    def test_fetch_positions_compatibility(self, mock_get_positions):
        """Test positions fetching using CCXT-compatible interface"""
        mock_get_positions.return_value = [
            {
                'coin': 'BTC',
                'position': {
                    'quantity': 0.1,
                    'entry_px': 41000.0,
                    'margin_used': 2000.0
                }
            }
        ]

        result = self.adapter.fetch_positions()

        assert len(result) == 1
        assert result[0]['symbol'] == 'BTC/USDC'
        assert result[0]['side'] == 'long'
        assert result[0]['contracts'] == 0.1
        assert result[0]['entryPrice'] == 41000.0