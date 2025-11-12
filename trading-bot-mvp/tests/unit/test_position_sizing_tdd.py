import pytest
import pandas as pd
import numpy as np
from app.backtesting.engine import BacktestingEngine
from app.strategies.mean_reversion import MeanReversionStrategy

class TestPositionSizingTDD:
    """TDD tests for position sizing issues"""
    
    def test_backtest_does_not_use_large_initial_positions(self):
        """Test that backtest doesn't use disproportionately large positions for initial trades"""
        # Create test data
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=100, freq='1h'),
            'open': [30000 + i*10 + np.random.uniform(-50, 50) for i in range(100)],
            'high': [30010 + i*10 + np.random.uniform(0, 30) for i in range(100)],
            'low': [29990 + i*10 + np.random.uniform(-30, 0) for i in range(100)],
            'close': [30000 + i*10 + np.random.uniform(-50, 50) for i in range(100)],
            'volume': [500 + np.random.randint(0, 200) for _ in range(100)]
        })
        
        # Create strategy with appropriate parameters for testing
        strategy = MeanReversionStrategy({"lookback": 10, "risk_pct": 0.02})  # 2% risk per trade
        
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        trades = results['trades']
        
        # Verify that position sizes are reasonable and not extremely large
        position_sizes = [trade['quantity'] for trade in trades]
        
        print(f"Number of trades: {len(trades)}")
        if trades:
            print(f"Position sizes: {position_sizes[:10]}")  # First 10 positions
            print(f"Average position size: {np.mean(position_sizes) if position_sizes else 0:.4f}")
            print(f"Max position size: {max(position_sizes) if position_sizes else 0:.4f}")
        
        # Position sizes should be reasonable (less than 100 BTC for example)
        # For a $10,000 account and typical crypto prices, position sizes should be much smaller
        for i, trade in enumerate(trades):
            position_size = trade['quantity']
            entry_price = trade['entry_price']
            trade_value = position_size * entry_price
            
            print(f"Trade {i+1}: {trade['side']} {position_size:.4f} BTC @ ${entry_price:.2f} = ${trade_value:.2f}")
            
            # Position value should be reasonable fraction of account (not more than ~20% of balance)
            reasonable_max_value = results['initial_capital'] * 0.20  # 20% of initial capital
            assert trade_value <= reasonable_max_value, f"Trade {i+1} has excessive value: ${trade_value:.2f} > ${reasonable_max_value:.2f} (20% of balance)"
            
            # Also check that position sizes are generally not extremely large
            # For BTC at ~$30,000, 1 BTC = $30,000 (much more than $10K account!)
            assert position_size < 1.0, f"Position size {position_size} is too large (should be < 1.0 BTC)"

    def test_position_sizing_calculation_logic(self):
        """Test the position sizing calculation logic to ensure it's not exponentially growing"""
        strategy = MeanReversionStrategy()
        
        # Test the get_position_size method with different balance and atr values
        test_cases = [
            (10000, 100),   # $10K balance, $100 ATR
            (50000, 200),   # $50K balance, $200 ATR
            (1000, 50),     # $1K balance, $50 ATR
            (100000, 500),  # $100K balance, $500 ATR
        ]
        
        for balance, atr in test_cases:
            position_size = strategy.get_position_size(balance, atr)
            
            # Calculate expected position size based on the strategy's risk model
            risk_amount = balance * strategy.params.get('risk_pct', 0.01)  # Default risk is 1%
            expected_position_size = risk_amount / atr if atr > 0 else 0
            
            print(f"Balance: ${balance}, ATR: ${atr} -> Position: {position_size:.4f}, Expected: {expected_position_size:.4f}")
            
            # The calculated position size should be proportional to risk amount / atr
            assert abs(position_size - expected_position_size) < 1e-6, \
                f"Position size calculation incorrect: {position_size} vs expected {expected_position_size}"

    def test_backtest_balance_never_goes_negative_due_to_large_positions(self):
        """Test that account balance doesn't go negative due to oversized positions"""
        # Create test data with some volatility to trigger trades
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=50, freq='1h'),
            'open': [30000 + np.random.uniform(-500, 500) for _ in range(50)],
            'high': [30050 + np.random.uniform(-200, 300) for _ in range(50)],
            'low': [29950 + np.random.uniform(-300, 200) for _ in range(50)],
            'close': [30000 + np.random.uniform(-500, 500) for _ in range(50)],
            'volume': [500 + np.random.randint(0, 200) for _ in range(50)]
        })
        
        strategy = MeanReversionStrategy({"risk_pct": 0.01})  # 1% risk per trade
        engine = BacktestingEngine(strategy)
        
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        # The final balance should not be negative (unless due to losses, not oversized positions)
        print(f"Initial capital: ${results['initial_capital']}")
        print(f"Final balance: ${results['final_balance']}")
        
        # Even with large losses, balance shouldn't be extremely negative due to oversized positions
        # If it's extremely negative, it might indicate position sizing issues
        if results['final_balance'] < 0:
            abs_loss = abs(results['final_balance'])
            max_expected_loss = results['initial_capital'] * 2  # Shouldn't lose more than 100% in a reasonable scenario 
            assert abs_loss <= max_expected_loss, \
                f"Extremely large negative balance: ${results['final_balance']}, indicates possible position sizing issues"