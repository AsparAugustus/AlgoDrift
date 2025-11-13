import pytest
from app.trading.executor import OrderExecutor
from unittest.mock import Mock, patch

class TestOrderExecutor:
    """Tests for order execution (paper trading)"""
    
    @pytest.fixture
    def executor(self):
        executor = OrderExecutor(live_mode=False)  # Paper trading
        return executor
    
    def test_executor_initializes_in_paper_mode(self, executor):
        """Executor should initialize in paper trading mode"""
        assert executor.live_mode is False
        assert executor.positions == {}
    
    def test_place_order_in_paper_mode_returns_order_dict(self, executor):
        """Paper trading should return simulated order"""
        order = executor.place_order(
            symbol='BTC/USDT',
            side='BUY',
            quantity=0.5,
            price=50000,
            order_type='market'
        )
        
        assert order is not None
        assert 'order_id' in order
        assert 'symbol' in order
        assert 'side' in order
        assert 'quantity' in order
    
    def test_paper_trading_tracks_positions(self, executor):
        """Paper trading should track open positions"""
        executor.place_order(
            symbol='BTC/USDT',
            side='BUY',
            quantity=0.5,
            price=50000,
        )
        
        assert 'BTC/USDT' in executor.positions
        assert executor.positions['BTC/USDT']['quantity'] == 0.5
    
    def test_close_order_updates_position(self, executor):
        """Closing order should update position"""
        # Open position
        executor.place_order(
            symbol='BTC/USDT',
            side='BUY',
            quantity=0.5,
            price=50000,
        )
        
        # Close position
        executor.close_order(
            symbol='BTC/USDT',
            price=51000,
        )
        
        assert executor.positions['BTC/USDT']['quantity'] == 0