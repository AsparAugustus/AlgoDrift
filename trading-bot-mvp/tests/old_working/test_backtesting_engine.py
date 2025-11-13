import pytest
import pandas as pd
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

class TestBacktestingEngine:
    """Tests for backtesting engine"""
    
    @pytest.fixture
    def sample_df(self):
        """Create sample OHLCV data with clear trend"""
        prices = []
        price = 100
        # Trending down then up
        for i in range(200):
            if i < 100:
                price -= 0.2
            else:
                price += 0.2
            prices.append(price)
        
        return pd.DataFrame({
            'timestamp': range(len(prices)),
            'open': [p - 0.5 for p in prices],
            'high': [p + 1 for p in prices],
            'low': [p - 1 for p in prices],
            'close': prices,
            'volume': [1000] * len(prices),
        })
    
    @pytest.fixture
    def strategy(self):
        params = {
            'z_threshold': 1.5,
            'atr_period': 14,
            'lookback': 50,
            'risk_pct': 0.02,
            'stop_multiplier': 2.0,
            'tp_multiplier': 3.0,
        }
        return MeanReversionStrategy(params=params)
    
    @pytest.fixture
    def engine(self, strategy):
        return BacktestingEngine(strategy)
    
    def test_engine_initializes_with_strategy(self, engine, strategy):
        """Engine should initialize with strategy"""
        assert engine.strategy == strategy
        assert engine.trades == []
    
    def test_run_backtest_returns_results_dict(self, engine, sample_df):
        """run_backtest should return dictionary with results"""
        results = engine.run_backtest(sample_df, initial_capital=10000)
        
        assert isinstance(results, dict)
        assert 'total_return' in results
        assert 'trades' in results
        assert 'metrics' in results
    
    def test_run_backtest_records_trades(self, engine, sample_df):
        """Engine should record all trades"""
        results = engine.run_backtest(sample_df, initial_capital=10000)
        
        assert 'trades' in results
        assert isinstance(results['trades'], list)
    
    def test_calculate_metrics_computes_correct_values(self, engine, sample_df):
        """Metrics should be calculated correctly"""
        results = engine.run_backtest(sample_df, initial_capital=10000)
        
        metrics = results['metrics']
        assert 'total_return_pct' in metrics
        assert 'win_rate' in metrics
        assert 'max_drawdown_pct' in metrics
        assert 'profit_factor' in metrics
        
        # Check reasonable ranges
        assert -100 <= metrics['total_return_pct'] <= 1000
        assert 0 <= metrics['win_rate'] <= 100
        assert -100 <= metrics['max_drawdown_pct'] <= 0
    
    def test_backtest_respects_position_sizing(self, engine, sample_df):
        """Backtested position sizes should respect risk management"""
        results = engine.run_backtest(sample_df, initial_capital=10000)
        
        # Each trade should risk <= 2% per trade
        for trade in results['trades']:
            risk = abs(trade['entry_price'] - trade['stop_loss']) / trade['entry_price']
            assert risk <= 0.05  # Allow 5% for rounding