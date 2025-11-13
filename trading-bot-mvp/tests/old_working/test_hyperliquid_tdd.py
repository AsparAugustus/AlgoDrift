import pytest
from unittest.mock import Mock, patch, MagicMock
from app.exchanges.hyperliquid import HyperliquidExchange, HyperliquidPaperTrader

class TestHyperliquidIntegrationTDD:
    """TDD tests for Hyperliquid integration"""
    
    def test_hyperliquid_exchange_initialization(self):
        """Test that Hyperliquid exchange can be initialized"""
        # According to TDD: Write the test first, then implement to pass it
        
        # Try to initialize with testnet (default)
        exchange = HyperliquidExchange(testnet=True)
        
        assert exchange is not None
        assert exchange.testnet is True
        print("✅ Hyperliquid exchange initialized successfully with testnet=True")
        
    def test_hyperliquid_fetch_ohlcv(self):
        """Test that OHLCV data can be fetched from Hyperliquid"""
        # Create mock exchange
        with patch('app.exchanges.hyperliquid.ccxt.binance') as mock_ccxt_constructor:
            mock_exchange = Mock()
            mock_exchange.fetch_ohlcv.return_value = [
                [1672531200000, 30000, 30500, 29500, 30200, 1000],
                [1672534800000, 30200, 30700, 30000, 30400, 1200],
                [1672538400000, 30400, 30900, 30200, 30600, 1100]
            ]
            mock_ccxt_constructor.return_value = mock_exchange
            
            exchange = HyperliquidExchange(testnet=True)
            df = exchange.fetch_ohlcv('BTC/USDC', timeframe='1h', limit=3)
            
            assert df is not None
            assert len(df) == 3
            assert 'timestamp' in df.columns
            assert 'open' in df.columns
            assert 'close' in df.columns
            print("✅ OHLCV data fetched and converted to DataFrame successfully")
    
    def test_hyperliquid_place_order(self):
        """Test placing orders on Hyperliquid"""
        with patch('app.exchanges.hyperliquid.ccxt.binance') as mock_ccxt_constructor:
            mock_exchange = Mock()
            mock_exchange.create_market_order.return_value = {
                'id': 'order-123',
                'symbol': 'BTC/USDC',
                'side': 'buy',
                'amount': 0.1,
                'price': 30000,
                'status': 'closed'
            }
            mock_ccxt_constructor.return_value = mock_exchange
            
            exchange = HyperliquidExchange(testnet=True)
            order = exchange.place_order('BTC/USDC', 'buy', 'market', 0.1, 30000)
            
            assert order is not None
            assert order['id'] == 'order-123'
            assert order['status'] == 'closed'
            print("✅ Order placement works successfully")
    
    def test_hyperliquid_paper_trader_initialization(self):
        """Test that Hyperliquid paper trader can be initialized"""
        paper_trader = HyperliquidPaperTrader(initial_balance=10000.0)
        
        assert paper_trader is not None
        assert paper_trader.balance == 10000.0
        assert paper_trader.initial_balance == 10000.0
        print("✅ Paper trader initialized successfully")
    
    def test_hyperliquid_paper_trader_buy_order(self):
        """Test that paper trader can execute buy orders"""
        paper_trader = HyperliquidPaperTrader(initial_balance=10000.0)
        
        # Place a paper buy order
        order = paper_trader.place_order('BTC/USDC', 'buy', 'market', 0.1, 30000)
        
        assert order is not None
        assert order['id'].startswith('paper-')
        assert order['side'] == 'buy'
        
        # Check that balance decreased
        expected_balance = 10000.0 - (0.1 * 30000)  # Less fees
        assert paper_trader.balance < expected_balance  # Account for fees
        
        print("✅ Paper trader buy order executed successfully")
    
    def test_hyperliquid_paper_trader_sell_order(self):
        """Test that paper trader can execute sell orders"""
        paper_trader = HyperliquidPaperTrader(initial_balance=10000.0)
        
        # First place a buy to establish position (this will decrease balance)
        buy_order = paper_trader.place_order('BTC/USDC', 'buy', 'market', 0.1, 30000)
        balance_after_buy = paper_trader.balance
        
        # Check that balance decreased after buy (due to purchase cost and fees)
        assert balance_after_buy < 10000.0, f"Balance should decrease after buy: {balance_after_buy} < 10000.0"
        
        # Then place a sell order to partially close position (this should increase balance)
        sell_order = paper_trader.place_order('BTC/USDC', 'sell', 'market', 0.05, 31000)  # Higher price = profit
        balance_after_sell = paper_trader.balance
        
        # Check that balance increased after profitable sell (relative to after buy)
        # The sell gives us cash back plus profit from that portion
        assert balance_after_sell > balance_after_buy, f"Balance should increase after profitable sell: {balance_after_sell} > {balance_after_buy}"
        
        # Also verify that the position size is now reduced
        positions = paper_trader.get_positions()
        assert 'BTC/USDC' in positions
        assert positions['BTC/USDC']['size'] == 0.05  # Started with 0.1, sold 0.05, so 0.05 remains
        
        print(f"✅ Paper trader sell order executed: balance increased from {balance_after_buy:.2f} to {balance_after_sell:.2f}")
    
    def test_hyperliquid_fetch_balance(self):
        """Test fetching account balance"""
        with patch('app.exchanges.hyperliquid.ccxt.binance') as mock_ccxt_constructor:
            mock_exchange = Mock()
            mock_exchange.fetch_balance.return_value = {
                'total': {'USDC': 10000.0},
                'free': {'USDC': 9500.0},
                'used': {'USDC': 500.0}
            }
            mock_ccxt_constructor.return_value = mock_exchange
            
            exchange = HyperliquidExchange(testnet=True)
            balance = exchange.fetch_balance()
            
            assert balance is not None
            assert 'total' in balance
            assert balance['total']['USDC'] == 10000.0
            print("✅ Balance fetching works successfully")

    def test_validate_order_params(self):
        """Test order parameter validation"""
        with patch('app.exchanges.hyperliquid.ccxt.binance') as mock_ccxt_constructor:
            mock_exchange = Mock()
            mock_exchange.load_markets.return_value = {
                'BTC/USDC': {
                    'symbol': 'BTC/USDC',
                    'active': True,
                    'limits': {'amount': {'min': 0.001}}
                }
            }
            mock_ccxt_constructor.return_value = mock_exchange
            
            exchange = HyperliquidExchange(testnet=True)
            
            # Test valid parameters
            is_valid = exchange.validate_order_params(
                symbol='BTC/USDC',
                side='buy',
                amount=0.1,
                price=30000,
                order_type='limit'
            )
            
            assert is_valid is True
            print("✅ Order parameter validation works for valid inputs")
            
            # Test invalid side
            is_invalid = exchange.validate_order_params(
                symbol='BTC/USDC',
                side='invalid_side',
                amount=0.1,
                price=30000,
                order_type='limit'
            )
            
            assert is_invalid is False
            print("✅ Order parameter validation correctly rejects invalid inputs")