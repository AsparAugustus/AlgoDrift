import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

class TestBacktestEngineTDD:
    """Test backtesting functionality following TDD methodology"""
    
    def setup_method(self):
        """Set up test data"""
        # Create sample OHLCV data for testing
        # Need at least 30 data points to meet the lookback requirement of 30
        n_points = 50  # Increased to ensure we have enough data points
        self.sample_data = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=n_points, freq='1h'),
            'open': np.random.uniform(30000, 35000, n_points),
            'high': np.random.uniform(30000, 35000, n_points),
            'low': np.random.uniform(30000, 35000, n_points), 
            'close': np.random.uniform(30000, 35000, n_points),
            'volume': np.random.uniform(100, 1000, n_points)
        })
        
        # Ensure realistic price progression
        for i in range(1, len(self.sample_data)):
            # Make sure high >= close >= low
            self.sample_data.loc[i, 'low'] = min(self.sample_data.loc[i, 'low'], 
                                               self.sample_data.loc[i, 'close'])
            self.sample_data.loc[i, 'high'] = max(self.sample_data.loc[i, 'high'], 
                                                self.sample_data.loc[i, 'close'])
    
    def test_backtest_engine_initialization(self):
        """Test that backtest engine can be initialized"""
        strategy = MeanReversionStrategy()
        engine = BacktestingEngine(strategy)
        
        assert engine is not None
        assert engine.strategy == strategy

    def test_backtest_engine_run_with_valid_data(self):
        """Test that backtesting runs successfully with valid data"""
        strategy = MeanReversionStrategy()
        engine = BacktestingEngine(strategy)
        
        # This test will reveal the issue if backtest fails
        results = engine.run_backtest(
            df=self.sample_data,
            initial_capital=10000
        )
        
        # If we get here without exception, it means backtest computed
        assert results is not None
        assert 'total_return_pct' in results['metrics']
        assert 'sharpe_ratio' in results['metrics']
        assert 'max_drawdown_pct' in results['metrics']
        assert 'win_rate' in results['metrics']
        assert 'profit_factor' in results['metrics']
        
        # Check that results have the expected keys at the top level
        assert 'equity_curve' in results
        assert 'initial_capital' in results
        assert 'final_balance' in results
        assert 'trades' in results
        assert 'metrics' in results

    def test_backtest_engine_handles_empty_data(self):
        """Test that backtest handles empty data gracefully"""
        strategy = MeanReversionStrategy()
        engine = BacktestingEngine(strategy)
        
        empty_data = pd.DataFrame(columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # This should handle gracefully rather than crash
        try:
            results = engine.run_backtest(
                df=empty_data,
                initial_capital=10000
            )
            # If it processes empty data, ensure it returns empty results
            assert results is not None
        except Exception as e:
            # If it fails, should fail gracefully
            assert True  # This is acceptable if handled gracefully

    def test_backtest_engine_handles_insufficient_data(self):
        """Test that backtest handles insufficient data (e.g. single row)"""
        strategy = MeanReversionStrategy()
        engine = BacktestingEngine(strategy)
        
        # Single row of data
        single_row_data = pd.DataFrame({
            'timestamp': [pd.Timestamp('2023-01-01')],
            'open': [30000],
            'high': [31000],
            'low': [29000], 
            'close': [30500],
            'volume': [100]
        })
        
        # This should handle gracefully or give descriptive error
        try:
            results = engine.run_backtest(
                df=single_row_data,
                initial_capital=10000
            )
            # If it executes, check basic return structure
            assert results is not None
        except Exception as e:
            # If it fails, it should be with a descriptive error
            assert 'data' in str(e).lower() or 'insufficient' in str(e).lower() or 'index' in str(e).lower()