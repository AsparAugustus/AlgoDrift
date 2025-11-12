import pandas as pd
import numpy as np
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

def test_backtest_with_mean_reversion_data():
    """Test backtest with data that should actually trigger mean reversion signals"""
    print("Creating test data designed to trigger mean reversion signals...")
    
    n_points = 100
    base_price = 30000
    
    # Create price series that includes mean reversion opportunities
    # Start with a stable base price
    prices = [base_price]*25  # 25 points of stability
    
    # Then have a sharp deviation (creating mean reversion opportunity)
    prices += [base_price * 0.95]  # Sharp drop (5%)
    prices += [base_price * 0.93]  # Even lower
    prices += [base_price * 0.94]  # Small bounce
    for i in range(10):  # Gradual recovery
        prices.append(prices[-1] * 1.02)
    
    # Then add some more stability followed by overcorrection
    for i in range(20):  # Stabilize around 30800
        prices.append(30800 + np.random.uniform(-50, 50))
    
    # Sharp spike upward (mean reversion opportunity from top)
    prices += [30800 * 1.05]  # Sharp rise (5%)
    prices += [30800 * 1.07]  # Even higher
    prices += [30800 * 1.06]  # Small adjustment
    for i in range(10):  # Gradual correction back
        prices.append(prices[-1] * 0.99)
    
    # Fill up to n_points with random small fluctuations
    while len(prices) < n_points:
        prices.append(prices[-1] + np.random.uniform(-10, 10))
    
    # Create the DataFrame
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2023-01-01', periods=n_points, freq='1h'),
        'open': prices + np.random.uniform(-10, 10, n_points),
        'high': [p + abs(np.random.uniform(5, 20)) for p in prices],
        'low': [p - abs(np.random.uniform(5, 20)) for p in prices],
        'close': prices,
        'volume': np.random.uniform(100, 1000, n_points)
    })

    # Ensure realistic price relationships
    for i in range(len(df)):
        df.loc[i, 'open'] = max(df.loc[i, 'low'], min(df.loc[i, 'open'], df.loc[i, 'high']))
        df.loc[i, 'close'] = max(df.loc[i, 'low'], min(df.loc[i, 'close'], df.loc[i, 'high']))
    
    # Test with a strategy designed for testing
    strategy = MeanReversionStrategy('TestStrategy', {
        'lookback': 10,
        'z_threshold': 0.8,  # Lower threshold to trigger more signals
        'atr_period': 5,     # Smaller ATR period
        'risk_pct': 0.02     # 2% risk per trade
    })

    print(f"Strategy parameters:")
    print(f"  lookback: {strategy.params['lookback']}")
    print(f"  z_threshold: {strategy.params['z_threshold']}")
    print(f"  atr_period: {strategy.params['atr_period']}")
    
    # Test the strategy with the data to see if it generates signals
    print(f"\\nTesting signal generation on our test data...")
    signals = []
    for i in range(5, min(25, len(df))):  # Check first 20 points
        sub_df = df.iloc[:i+1]
        signal = strategy.check_signal(sub_df)
        if signal:
            signals.append((i, signal, sub_df.iloc[-1]['close']))
            print(f"  Signal at point {i}: {signal} at price {sub_df.iloc[-1]['close']:.2f}")
    
    print(f"\\nDetected {len(signals)} signals in manual testing")
    
    # Run the actual backtest
    engine = BacktestingEngine(strategy)
    results = engine.run_backtest(df=df, initial_capital=10000)
    
    print(f"\\nActual Backtest Results:")
    print(f"  Total trades executed: {len(results['trades'])}")
    print(f"  Final balance: {results['final_balance']:.2f}")
    print(f"  Total return %: {results['metrics']['total_return_pct']:.2f}%")
    print(f"  Win rate: {results['metrics']['win_rate']:.2f}%")
    print(f"  Sharpe ratio: {results['metrics']['sharpe_ratio']:.2f}")
    print(f"  Max drawdown: {results['metrics']['max_drawdown_pct']:.2f}%")
    
    if len(results['trades']) > 0:
        print(f"  Trade details:")
        for i, trade in enumerate(results['trades'][:5]):  # Show first 5 trades
            print(f"    Trade {i+1}: {trade['side']} {trade['quantity']:.4f} @ {trade['entry_price']:.2f} -> {trade['exit_price']:.2f}, P&L: {trade['pnl']:.2f}")
    
    return len(results['trades']) > 0, results

def test_simple_strategy():
    """Test with a simple strategy that will definitely generate signals"""
    from app.strategies.base import BaseStrategy
    from app.utils.indicators import Indicators
    
    class SimpleBuyStrategy(BaseStrategy):
        def __init__(self):
            super().__init__("SimpleBuyStrategy", {"lookback": 2})
        
        def check_signal(self, df):
            # Buy every 10th data point to ensure we get signals
            if len(df) > 5 and len(df) % 15 == 0:  # Every 15th point after 5th
                return 'BUY'
            return None
        
        def get_position_size(self, balance, atr):
            # Use 10% of balance (or 1% of balance divided by ATR if ATR > 0)
            risk_amount = balance * 0.01
            atr_value = atr if atr > 0 else 10  # Use 10 as default if ATR is 0
            return risk_amount / atr_value
            
        def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
            if is_long:
                stop_loss = entry_price - (2 * atr)
                take_profit = entry_price + (3 * atr)
            else:  # Short
                stop_loss = entry_price + (2 * atr)
                take_profit = entry_price - (3 * atr)
            return stop_loss, take_profit
    
    print(f"\\n--- Testing simple strategy that should generate signals ---")
    
    # Use same test data
    n_points = 100
    base_price = 30000
    
    prices = [base_price]*5  # Just need 5 stable points to start
    for i in range(5, n_points):
        # Add some random walk for variation
        prices.append(prices[-1] + np.random.uniform(-20, 20))
    
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2023-01-01', periods=n_points, freq='1h'),
        'open': [p + np.random.uniform(-5, 5) for p in prices],
        'high': [p + abs(np.random.uniform(1, 10)) for p in prices],
        'low': [p - abs(np.random.uniform(1, 10)) for p in prices],
        'close': prices,
        'volume': np.random.uniform(100, 1000, n_points)
    })

    # Ensure realistic price relationships
    for i in range(len(df)):
        df.loc[i, 'open'] = max(df.loc[i, 'low'], min(df.loc[i, 'open'], df.loc[i, 'high']))
        df.loc[i, 'close'] = max(df.loc[i, 'low'], min(df.loc[i, 'close'], df.loc[i, 'high']))
    
    # Test simple strategy
    strategy = SimpleBuyStrategy()
    engine = BacktestingEngine(strategy)
    results = engine.run_backtest(df=df, initial_capital=10000)
    
    print(f"\\nSimple Strategy Backtest Results:")
    print(f"  Total trades executed: {len(results['trades'])}")
    print(f"  Final balance: {results['final_balance']:.2f}")
    print(f"  Total return %: {results['metrics']['total_return_pct']:.2f}%")
    
    if len(results['trades']) > 0:
        print(f"  Trades were executed - backtest is working properly!")
        for i, trade in enumerate(results['trades'][:3]):
            print(f"    Trade {i+1}: {trade['side']} @ {trade['entry_price']:.2f} -> {trade['exit_price']:.2f}")
    else:
        print(f"  Still no trades - there might be another issue...")
    
    return len(results['trades']) > 0, results

if __name__ == "__main__":
    print("=== Testing backtest with mean reversion data ===")
    has_trades_mr, results_mr = test_backtest_with_mean_reversion_data()
    
    has_trades_simple, results_simple = test_simple_strategy()
    
    if has_trades_mr or has_trades_simple:
        print("\\n✅ SUCCESS: Backtesting is now working and generating trades!")
    else:
        print("\\n❌ ISSUE: Backtesting still not generating trades")
        print("   This could be due to:")
        print("   1. Exit conditions are too strict")
        print("   2. Stop loss/take profit levels are not met")
        print("   3. Position size calculation returning zero")
        print("   4. Commission costs eating up profits")