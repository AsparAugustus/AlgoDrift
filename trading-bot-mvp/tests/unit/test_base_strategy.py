import pytest
import pandas as pd
from app.strategies.base import BaseStrategy

class DummyStrategy(BaseStrategy):
    """Concrete implementation for testing"""
    
    def check_signal(self, df):
        return None
    
    def get_position_size(self, balance: float, atr: float):
        return 0

class TestBaseStrategy:
    """Tests for base strategy interface"""
    
    @pytest.fixture
    def strategy(self):
        return DummyStrategy(name="test", params={})
    
    def test_strategy_initializes_with_name_and_params(self, strategy):
        """Strategy should initialize with name and parameters"""
        assert strategy.name == "test"
        assert isinstance(strategy.params, dict)
    
    def test_strategy_has_required_methods(self, strategy):
        """Strategy should have required methods"""
        assert hasattr(strategy, 'check_signal')
        assert hasattr(strategy, 'get_position_size')
        assert callable(strategy.check_signal)
        assert callable(strategy.get_position_size)
    
    def test_strategy_validate_params(self, strategy):
        """Strategy should validate parameters"""
        valid = strategy.validate_params()
        assert isinstance(valid, bool)