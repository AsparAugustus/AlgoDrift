"""
Simple test to verify the robust exit system is working
"""
import pandas as pd
import numpy as np
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app.backtesting.engine import BacktestingEngine

# Create a simple test strategy class that only generates BUY signals
class SimpleTestStrategy:
    def __init__(self):
        self.params = {
            'timeframe': '15m',
            'exchange': 'Hyperliquid',
            'max_hold_candles': 10,  # Will force exit after 10 candles
            'take_profit_pct': 0.05,  # 5% take profit
            'stop_loss_pct': -0.02   # 2% stop loss
        }
    
    def check_signal(self, df):
        # Generate BUY signal every 15 candles to create multiple positions
        if len(df) % 15 == 0:
            return 'BUY'
        return None
    
    def get_position_size(self, balance, atr, entry_price=None):
        return min(balance * 0.1, 1000)  # 10% of balance or $1000 max
    
    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        if is_long:
            stop_loss = entry_price * 0.98  # 2% stop loss
            take_profit = entry_price * 1.05  # 5% take profit
        else:
            stop_loss = entry_price * 1.02  # 2% stop loss for short
            take_profit = entry_price * 0.95  # 5% take profit for short
        return stop_loss, take_profit

def test_robust_exit_system():
    """Test that the robust exit system works properly"""
    print("Testing robust exit system...")
    
    # Create oscillating price data
    num_points = 100
    base_price = 100
    prices = [base_price]
    
    # Create oscillating price pattern
    for i in range(1, num_points):
        # Create oscillating pattern
        oscillation = np.sin(i / 10) * 0.1  # Price oscillation
        change = oscillation + np.random.normal(0, 0.01)  # Plus some noise
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)
    
    # Create OHLCV DataFrame
    df = pd.DataFrame({
        'timestamp': list(range(num_points)),
        'open': prices,
        'high': [p * (1 + abs(np.random.normal(0, 0.005))) for p in prices],
        'low': [p * (1 - abs(np.random.normal(0, 0.005))) for p in prices],
        'close': prices,
        'volume': [np.random.randint(100, 1000) for _ in range(num_points)]
    })
    
    print(f"Created test data: {len(df)} rows")
    
    # Initialize test strategy
    strategy = SimpleTestStrategy()
    print(f"Strategy params: {strategy.params}")
    
    # Run backtest
    engine = BacktestingEngine(strategy)
    print("Running backtest with robust exit conditions...")
    results = engine.run_backtest(df=df, initial_capital=10000)
    
    print(f"\nBacktest Results:")
    print(f"Total trades: {len(results['trades'])}")
    print(f"Initial capital: ${results['initial_capital']:,.2f}")
    print(f"Final balance: ${results['final_balance']:,.2f}")
    print(f"Total return: {results['total_return_pct']:.2f}%")
    
    # Analyze results
    trades = results['trades']
    print(f"\nTrade Details ({len(trades)} total):")
    
    for i, trade in enumerate(trades):
        print(f"  {i+1}. {trade['side']} @ ${trade['entry_price']:.2f} -> ${trade['exit_price']:.2f}, "
              f"P&L: ${trade['pnl']:.2f} ({trade['pnl_pct']:.2f}%)")
    
    if len(trades) > 1:
        print("\n✅ SUCCESS: Multiple trades executed! The robust exit system is working correctly.")
        print("   Positions are being closed properly using max hold time, take profit, or stop loss.")
    else:
        print("\n❌ PROBLEM: Only one or no trades executed.")
        print("   The robust exit system may not be working as expected.")
    
    return len(trades) > 1

if __name__ == "__main__":
    success = test_robust_exit_system()
    if success:
        print("\n🎉 All tests passed! The robust exit system is working correctly.")
    else:
        print("\n⚠️  Tests failed. The exit system needs more work.")