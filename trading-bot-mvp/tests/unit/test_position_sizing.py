import pytest
from app.risk_management.position_sizing import RiskManager

class TestRiskManager:
    """Tests for risk management"""
    
    @pytest.fixture
    def manager(self):
        return RiskManager(risk_per_trade=0.01, max_concurrent=3)
    
    def test_risk_manager_initializes(self, manager):
        """Manager should initialize with parameters"""
        assert manager.risk_per_trade == 0.01
        assert manager.max_concurrent == 3
    
    def test_calculate_position_size_with_fixed_risk(self, manager):
        """Should calculate correct position size"""
        balance = 10000
        entry_price = 100
        stop_loss = 95
        
        pos_size = manager.calculate_position_size(balance, entry_price, stop_loss)
        
        # Risk = $100 (1% of 10k), Stop dist = $5, Pos size = $100/$5 = 20 units
        assert abs(pos_size - 20) < 0.1
    
    def test_validate_trade_respects_max_position(self, manager):
        """Should validate trade meets constraints"""
        # With 10% max position per trade (default), we can have max $1000 position value
        # So for entry_price of $50, can have max position of 20 units
        valid = manager.validate_trade(
            position_size=15,  # 15 * $50 = $750 which is < 10% of $10k
            balance=10000,
            entry_price=50
        )
        
        assert valid is True
    
    def test_validate_trade_rejects_oversized(self, manager):
        """Should reject oversized positions"""
        valid = manager.validate_trade(
            position_size=500,
            balance=10000,
            entry_price=50
        )
        
        # 500 * 50 = $25000, which is 250% of $10k - should be invalid
        assert valid is False