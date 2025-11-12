import pytest
import pandas as pd
import numpy as np
from app.utils.indicators import Indicators

class TestIndicators:
    """Tests for technical indicator calculations"""
    
    @pytest.fixture
    def sample_df(self):
        """Create sample OHLCV data"""
        return pd.DataFrame({
            'timestamp': range(1000, 1100),
            'open': np.random.uniform(100, 110, 100),
            'high': np.random.uniform(110, 120, 100),
            'low': np.random.uniform(90, 100, 100),
            'close': np.random.uniform(100, 110, 100),
            'volume': np.random.uniform(1000, 2000, 100),
        })
    
    def test_calculate_atr_returns_series(self, sample_df):
        """ATR should return pandas Series"""
        atr = Indicators.calculate_atr(sample_df, period=14)
        
        assert isinstance(atr, pd.Series)
        assert len(atr) == len(sample_df)
    
    def test_calculate_atr_handles_edge_cases(self, sample_df):
        """ATR with period > data length should handle gracefully"""
        atr = Indicators.calculate_atr(sample_df, period=200)
        
        assert isinstance(atr, pd.Series)
        # When period > data length, ATR should be NaN for all values
        assert atr.isna().all()
    
    def test_calculate_atr_first_values_are_nan(self, sample_df):
        """First N-1 ATR values should be NaN"""
        atr = Indicators.calculate_atr(sample_df, period=14)
        
        assert atr.iloc[:13].isna().all()
        assert not atr.iloc[13:].isna().all()
    
    def test_calculate_sma_returns_series(self, sample_df):
        """SMA should return pandas Series"""
        sma = Indicators.calculate_sma(sample_df['close'], period=20)
        
        assert isinstance(sma, pd.Series)
        assert len(sma) == len(sample_df)
    
    def test_calculate_sma_first_values_are_nan(self, sample_df):
        """First N-1 SMA values should be NaN"""
        sma = Indicators.calculate_sma(sample_df['close'], period=20)
        
        assert sma.iloc[:19].isna().all()
        assert not sma.iloc[19:].isna().all()
    
    def test_calculate_z_score_returns_series(self, sample_df):
        """Z-Score should return pandas Series"""
        z_score = Indicators.calculate_z_score(sample_df['close'], period=20)
        
        assert isinstance(z_score, pd.Series)
        assert len(z_score) == len(sample_df)
    
    def test_z_score_values_reasonable(self, sample_df):
        """Z-Score values should be reasonable (-4 to +4 typically)"""
        z_score = Indicators.calculate_z_score(sample_df['close'], period=20)
        
        # Remove NaN values
        z_valid = z_score.dropna()
        
        # Most values should be within -3 to +3
        assert (z_valid.abs() <= 5).sum() / len(z_valid) > 0.95
    
    def test_calculate_stddev_returns_series(self, sample_df):
        """Standard deviation should return pandas Series"""
        std = Indicators.calculate_stddev(sample_df['close'], period=20)
        
        assert isinstance(std, pd.Series)
        assert len(std) == len(sample_df)
        # All non-NaN values should be >= 0
        non_nan_values = std.dropna()
        assert (non_nan_values >= 0).all()
    
    def test_calculate_rsi_returns_series(self, sample_df):
        """RSI should return pandas Series"""
        rsi = Indicators.calculate_rsi(sample_df['close'], period=14)
        
        assert isinstance(rsi, pd.Series)
        assert len(rsi) == len(sample_df)
    
    def test_rsi_values_in_valid_range(self, sample_df):
        """RSI should be between 0 and 100"""
        rsi = Indicators.calculate_rsi(sample_df['close'], period=14)
        
        rsi_valid = rsi.dropna()
        assert (rsi_valid >= 0).all()
        assert (rsi_valid <= 100).all()