import pytest
import pandas as pd
import numpy as np
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

class TestEquityCurveVisualizationTDD:
    """Test equity curve and chart visualization functionality following TDD"""
    
    def test_equity_curve_structure(self):
        """Test that equity curve is structured properly for charting"""
        # Create test data
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=50, freq='1h'),
            'open': [30000 + i*10 for i in range(50)],
            'high': [30020 + i*10 for i in range(50)],
            'low': [29980 + i*10 for i in range(50)],
            'close': [30000 + i*10 for i in range(50)],
            'volume': [500] * 50
        })

        strategy = MeanReversionStrategy("Test", {"lookback": 5, "z_threshold": 0.5})
        engine = BacktestingEngine(strategy)
        
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        equity_curve = results['equity_curve']
        
        # Test the equity curve structure
        print(f"Equity curve length: {len(equity_curve)}")
        print(f"Equity curve type: {type(equity_curve)}")
        print(f"First few values: {equity_curve[:5] if len(equity_curve) > 5 else equity_curve}")
        
        # The equity curve should:
        # 1. Have same length as the number of data points processed
        # 2. Be in a format suitable for frontend charting
        # 3. Start with the initial capital amount
        assert len(equity_curve) > 0, "Equity curve should not be empty"
        assert isinstance(equity_curve, list), "Equity curve should be a list"
        assert equity_curve[0] == 10000, "Equity curve should start with initial capital"
        
    def test_trade_markers_structure(self):
        """Test that trade data includes necessary information for chart markers"""
        # Create test data
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=50, freq='1h'),
            'open': [30000 + i*10 for i in range(50)],
            'high': [30020 + i*10 for i in range(50)],
            'low': [29980 + i*10 for i in range(50)],
            'close': [30000 + i*10 for i in range(50)],
            'volume': [500] * 50
        })

        strategy = MeanReversionStrategy("Test", {"lookback": 5, "z_threshold": 0.5})
        engine = BacktestingEngine(strategy)
        
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        trades = results['trades']
        print(f"Number of trades: {len(trades)}")
        
        # Each trade should have necessary information for chart markers
        for i, trade in enumerate(trades):
            print(f"Trade {i}: {trade}")
            
        if len(trades) > 0:
            trade = trades[0]
            # Should have all necessary fields for charting
            assert 'side' in trade, "Trade should have 'side' field (BUY/SELL)"
            assert 'entry_time' in trade, "Trade should have 'entry_time' field"
            assert 'entry_price' in trade, "Trade should have 'entry_price' field"
            assert 'exit_time' in trade, "Trade should have 'exit_time' field"
            assert 'exit_price' in trade, "Trade should have 'exit_price' field"
            assert 'pnl' in trade, "Trade should have P&L information"
            
    def test_chart_data_preparation(self):
        """Test preparation of data suitable for charting"""
        # Create test data with some trades
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=100, freq='1h'),
            'open': [30000 + i*5 + np.random.uniform(-20, 20) for i in range(100)],
            'high': [30010 + i*5 + np.random.uniform(0, 10) for i in range(100)],
            'low': [29990 + i*5 + np.random.uniform(-10, 0) for i in range(100)],
            'close': [30000 + i*5 + np.random.uniform(-20, 20) for i in range(100)],
            'volume': [500 + np.random.randint(0, 200) for _ in range(100)]
        })

        strategy = MeanReversionStrategy("Test", {"lookback": 10, "z_threshold": 0.8})
        engine = BacktestingEngine(strategy)
        
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        # Check that the results contain all necessary data for charting
        assert 'equity_curve' in results, "Results should include equity curve"
        assert 'trades' in results, "Results should include trades"
        assert 'symbol' in results, "Results should include symbol"
        assert len(results['equity_curve']) > 0, "Equity curve should not be empty"
        
        # Test that we can prepare charting data
        chart_data = {
            'timestamps': df['timestamp'].tolist(),
            'prices': df['close'].tolist(),
            'equity_curve': results['equity_curve'],
            'trades': results['trades']
        }
        
        print(f"Chart data prepared with:")
        print(f"  - {len(chart_data['timestamps'])} timestamps")
        print(f"  - {len(chart_data['prices'])} price points")
        print(f"  - {len(chart_data['equity_curve'])} equity points")
        print(f"  - {len(chart_data['trades'])} trades")
        
        assert len(chart_data['prices']) == len(df), "Prices should match original data length"
        assert len(chart_data['timestamps']) == len(df), "Timestamps should match original data length"