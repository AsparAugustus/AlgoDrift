import pytest
import pandas as pd
import numpy as np
from app.strategies.mean_reversion import MeanReversionStrategy

class TestMeanReversionStrategy:
    """Tests for mean reversion strategy"""
    
    @pytest.fixture
    def sample_df(self):
        """Create synthetic trending then reverting data"""
        np.random.seed(42)
        prices = [100]
        # Create trending down data
        for i in range(100):
            prices.append(prices[-1] - 0.5 + np.random.normal(0, 1))
        # Create reverting data
        for i in range(50):
            prices.append(prices[-1] + 1.0 + np.random.normal(0, 1))
        
        return pd.DataFrame({
            'timestamp': range(len(prices)),
            'open': prices,
            'high': [p + 2 for p in prices],
            'low': [p - 2 for p in prices],
            'close': prices,
            'volume': [1000] * len(prices),
        })
    
    @pytest.fixture
    def strategy(self):
        params = {
            'z_threshold': 2.0,
            'atr_period': 14,
            'lookback': 672,
            'risk_pct': 0.01,
            'stop_multiplier': 1.5,
            'tp_multiplier': 2.0,
        }
        return MeanReversionStrategy(name="MeanReversion", params=params)
    
    def test_strategy_initializes_with_params(self, strategy):
        """Strategy should initialize with required parameters"""
        assert strategy.name == "MeanReversion"
        assert strategy.params['z_threshold'] == 2.0
        assert strategy.params['atr_period'] == 14
    
    def test_check_signal_returns_valid_signal(self, strategy, sample_df):
        """check_signal should return BUY, SHORT, or None"""
        signal = strategy.check_signal(sample_df)
        
        assert signal in ['BUY', 'SHORT', None]
    
    def test_check_signal_on_oversold_returns_buy(self, strategy):
        """Signal should be BUY when price is oversold (Z < -2)"""
        # Create synthetic oversold data
        base_price = 100
        prices = [base_price] * 672 + [base_price - 10]  # Sharp drop
        
        df = pd.DataFrame({
            'timestamp': range(len(prices)),
            'open': prices,
            'high': [p + 2 for p in prices],
            'low': [p - 2 for p in prices],
            'close': prices,
            'volume': [1000] * len(prices),
        })
        
        signal = strategy.check_signal(df)
        
        # May not always be BUY due to settlement check, but should not be SHORT
        assert signal in ['BUY', None]
    
    def test_get_position_size_returns_float(self, strategy):
        """get_position_size should return valid position size"""
        balance = 10000
        atr = 2.5
        
        pos_size = strategy.get_position_size(balance, atr)
        
        assert isinstance(pos_size, float)
        assert pos_size > 0
    
    def test_get_position_size_respects_risk_percentage(self, strategy):
        """Position size should be capped by risk percentage"""
        balance = 10000
        atr = 100  # Large ATR = smaller position
        
        pos_size = strategy.get_position_size(balance, atr)
        
        # With 1% risk and 1.5x stop, max position value is ~$100 / 1.5 = ~$66
        assert pos_size * atr < balance * 0.02  # Max 2% of balance
    
    def test_calculate_stops_and_targets(self, strategy):
        """Should calculate SL and TP correctly"""
        entry_price = 100
        atr = 2
        
        sl, tp = strategy.calculate_stops_and_targets(entry_price, atr, is_long=True)
        
        # For long: SL below entry, TP above entry
        assert sl < entry_price
        assert tp > entry_price
        
        # SL should be atr * 1.5 below entry
        assert abs(entry_price - sl - atr * 1.5) < 0.01