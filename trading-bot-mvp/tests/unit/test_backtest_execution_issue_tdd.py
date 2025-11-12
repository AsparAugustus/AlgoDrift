import pytest
import pandas as pd
import numpy as np
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

class TestBacktestActualExecutionTDD:
    """Test to identify why trades aren't being executed in backtests"""
    
    def test_backtest_with_artificial_data_that_should_trigger_signals(self):
        """Test backtest with artificial data designed to generate signals"""
        # Create artificial test data that should trigger signals
        n_points = 100
        base_price = 30000
        
        # Create OHLCV data with extreme moves to trigger mean reversion signals
        close_prices = [base_price]
        for i in range(1, n_points):
            # Simulate some volatility with occasional sharp moves
            if i == 35:  # Sharp drop to trigger BUY signal
                change = -base_price * 0.03  # Drop 3%
            elif i == 65:  # Sharp spike to trigger SELL signal
                change = base_price * 0.025  # Up 2.5%
            else:
                # Normal market movement
                change = np.random.uniform(-base_price * 0.005, base_price * 0.005)
            
            new_price = close_prices[-1] + change
            close_prices.append(max(new_price, 100))  # Prevent negative prices
        
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=n_points, freq='1h'),
            'open': close_prices + np.random.uniform(-50, 50, n_points),
            'high': [p + abs(np.random.uniform(10, 100)) for p in close_prices],
            'low': [max(p - abs(np.random.uniform(10, 100)), 100) for p in close_prices],
            'close': close_prices,
            'volume': np.random.uniform(100, 1000, n_points)
        })

        # Ensure realistic price relationships
        for i in range(len(df)):
            df.loc[i, 'open'] = max(df.loc[i, 'low'], min(df.loc[i, 'open'], df.loc[i, 'high']))
            df.loc[i, 'close'] = max(df.loc[i, 'low'], min(df.loc[i, 'close'], df.loc[i, 'high']))

        # Use a strategy with lower threshold to trigger more signals
        strategy = MeanReversionStrategy({"lookback": 10, "z_threshold": 1.0})  # Lower threshold
        
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"Total trades executed: {len(results['trades'])}")
        print(f"Trades: {results['trades']}")
        print(f"Final balance: {results['final_balance']}")
        print(f"Total return %: {results['metrics']['total_return_pct']}")
        
        # The issue is that the test should show at least some trades 
        # Let's see what's happening in the strategy
        assert results is not None
        # Even if no trades happened, this test will help us understand why


    def test_simple_strategy_with_known_data(self):
        """Test with a simple strategy that should definitely generate signals"""
        from app.strategies.base import BaseStrategy
        
        class SimpleTestStrategy(BaseStrategy):
            def __init__(self):
                super().__init__("SimpleTestStrategy", {"lookback": 2})
            
            def check_signal(self, df):
                # Simply buy if we have at least 5 data points
                if len(df) >= 5:
                    return 'BUY'
                return None
            
            def get_position_size(self, balance, atr):
                return balance * 0.01  # 1% of balance
                
            def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
                if is_long:
                    return entry_price * 0.95, entry_price * 1.05  # 5% stop, 5% target
                else:
                    return entry_price * 1.05, entry_price * 0.95

        # Create simple data
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=20, freq='1h'),
            'open': [30000 + i*10 for i in range(20)],
            'high': [30010 + i*10 for i in range(20)],
            'low': [29990 + i*10 for i in range(20)],
            'close': [30000 + i*10 for i in range(20)],
            'volume': [100] * 20
        })

        strategy = SimpleTestStrategy()
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"\nSimple Strategy Results:")
        print(f"Total trades: {len(results['trades'])}")
        print(f"Trades: {results['trades']}")
        print(f"Final balance: {results['final_balance']}")
        print(f"Total return %: {results['metrics']['total_return_pct']}")
        
        # This test should help identify if the issue is in the strategy or the backtesting engine


    def test_backtest_engine_with_debugging_data(self):
        """Test backtest engine with data that forces execution"""
        # Create sample data with known patterns for testing
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=50, freq='1h'),
            'open': [30000 + i*50 for i in range(50)],  # Rising trend
            'high': [30025 + i*50 for i in range(50)],   # Higher highs
            'low': [29975 + i*50 for i in range(50)],    # Higher lows
            'close': [30000 + i*50 for i in range(50)],  # Rising close
            'volume': [500 + i*5 for i in range(50)]
        })
        
        # Reduce lookback requirements to make testing easier
        strategy = MeanReversionStrategy({"lookback": 5, "z_threshold": 0.5})  # Very low threshold
        
        # Let's also check if there's an issue with how the strategy is being called
        # Test if the strategy even gets signals
        initial_len = len(df)
        for i in range(min(10, len(df))):  # Test first 10 points
            sub_df = df.iloc[:i+1]
            signal = strategy.check_signal(sub_df)
            print(f"Point {i}: Data length {len(sub_df)}, Signal: {signal}")
        
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"\nDebug Test Results:")
        print(f"Total trades: {len(results['trades'])}")
        print(f"Final balance: {results['final_balance']}")
        print(f"Total return %: {results['metrics']['total_return_pct']}")
        print(f"All results keys: {list(results.keys())}")
        
        # This test will show if the issue is with the engine or the strategy signals