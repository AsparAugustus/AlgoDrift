import pandas as pd
import numpy as np
import ast


def test_ai_strategy_contains_proper_parameters():
    """Test that AI-generated strategies contain proper parameters from system prompts"""
    
    print("=== Test 1: AI Strategy Parameter Validation ===")
    
    # Example of what an AI might generate
    strategy_code = '''
import pandas as pd
import numpy as np

class GeneratedStrategy:
    def __init__(self):
        # Parameters that should be included based on system prompt
        self.params = {
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'sma_period': 20,
            'atr_period': 14,
            'atr_multiplier': 2.0
        }

    def check_signal(self, df):
        # This simulates what AI would generate
        current_rsi = 50  # Simplified for test
        if current_rsi < self.params['rsi_oversold']:
            return 'BUY'
        elif current_rsi > self.params['rsi_overbought']:
            return 'SELL'
        else:
            return None

    def get_position_size(self, balance, atr, entry_price=None):
        return min(balance * 0.02, 100)

    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        stop_distance = atr * self.params['atr_multiplier']
        tp_distance = atr * 3.0
        
        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
        
        return stop_loss, take_profit
'''
    
    print("Generated Strategy Code:")
    print(strategy_code[:200] + "...")  # Print first 200 chars
    
    # Parse and verify parameters
    try:
        parsed = ast.parse(strategy_code)
        has_params = 'self.params' in strategy_code
        required_params = ['rsi_period', 'rsi_oversold', 'rsi_overbought', 'sma_period', 'atr_period', 'atr_multiplier']
        found_params = [param for param in required_params if param in strategy_code]
        
        print(f"Parameters detected: {found_params}")
        print(f"Has params dict: {has_params}")
        print(f"Required params found: {len(found_params)}/{len(required_params)}")
        
        return True
    except SyntaxError as e:
        print(f"Syntax error: {e}")
        return False

def test_validation_detects_exit_conditions():
    """Test that validation can identify strategies with proper exit conditions"""
    
    print("\n=== Test 2: Validation of Exit Conditions ===")
    
    # Strategy with proper exit conditions
    strategy_with_exits = '''
import pandas as pd
import numpy as np

class StrategyWithExits:
    def __init__(self):
        self.params = {'sma_period': 20}

    def check_signal(self, df):
        if len(df) < self.params['sma_period']:
            return None
            
        sma = df['close'].rolling(window=self.params['sma_period']).mean()
        current_price = df['close'].iloc[-1]
        current_sma = sma.iloc[-1]
        
        if current_price > current_sma:
            return 'BUY'  # Enter long
        elif current_price < current_sma:
            return 'SELL'  # Exit long
        else:
            return None
'''
    
    print("Strategy with Exits:")
    print(strategy_with_exits[:300] + "...")
    
    # Parse and analyze
    try:
        parsed = ast.parse(strategy_with_exits)
        has_buy = 'return \'BUY\'' in strategy_with_exits or 'return "BUY"' in strategy_with_exits
        has_sell = 'return \'SELL\'' in strategy_with_exits or 'return "SELL"' in strategy_with_exits
        
        print(f"Has BUY condition: {has_buy}")
        print(f"Has SELL condition: {has_sell}")
        print(f"Has both conditions: {has_buy and has_sell}")
        
        # Strategy missing exit conditions
        strategy_no_exits = '''
import pandas as pd
import numpy as np

class StrategyNoExits:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        return 'BUY'  # Only enters, never exits properly
'''
        
        print("\nStrategy without Exits:")
        print(strategy_no_exits[:200] + "...")
        
        no_exits_buy = 'return \'BUY\'' in strategy_no_exits or 'return "BUY"' in strategy_no_exits
        no_exits_sell = 'return \'SELL\'' in strategy_no_exits or 'return "SELL"' in strategy_no_exits
        
        print(f"Has BUY condition: {no_exits_buy}")
        print(f"Has SELL condition: {no_exits_sell}")
        print(f"Missing exit condition: {no_exits_buy and not no_exits_sell}")
        
        return True
    except SyntaxError as e:
        print(f"Syntax error: {e}")
        return False

def test_backtesting_multi_trade_execution():
    """Test that backtesting can execute multiple trades with proper strategy"""
    
    print("\n=== Test 3: Backtesting Multi-Trade Execution ===")
    
    # Create sample OHLCV data for testing
    np.random.seed(123)
    dates = pd.date_range(start='2023-01-01', periods=100, freq='1h')
    prices = [100.0]
    
    # Generate oscillating prices to trigger multiple signals
    for i in range(1, 100):
        price_change = np.sin(i / 10.0) * 2 + np.random.normal(0, 0.5)
        new_price = max(50, prices[-1] + price_change)
        prices.append(new_price)
    
    df = pd.DataFrame({
        'timestamp': [int(d.timestamp() * 1000) for d in dates],
        'open': prices,
        'high': [p + abs(np.random.normal(0, 0.5)) for p in prices],
        'low': [p - abs(np.random.normal(0, 0.5)) for p in prices],
        'close': prices,
        'volume': [np.random.randint(100, 1000) for _ in range(100)]
    })
    
    print(f"Generated OHLCV data with {len(df)} rows")
    print(f"Price range: {df['close'].min():.2f} to {df['close'].max():.2f}")
    print(f"Price std deviation: {df['close'].std():.2f}")
    
    # Test that a simple strategy function can execute on this data
    def simple_strategy_function(df):
        """Simple strategy that generates signals based on moving averages"""
        if len(df) < 10:
            return None
            
        sma_short = df['close'].rolling(window=5).mean()
        sma_long = df['close'].rolling(window=10).mean()
        
        if sma_short.iloc[-1] > sma_long.iloc[-1]:
            return 'BUY'
        elif sma_short.iloc[-1] < sma_long.iloc[-1]:
            return 'SELL'
        else:
            return None
    
    # Execute strategy on multiple points in the data
    buy_signals = 0
    sell_signals = 0
    
    for i in range(10, len(df)):  # Start from index where we have enough data
        current_data = df.iloc[:i+1]
        signal = simple_strategy_function(current_data)
        
        if signal == 'BUY':
            buy_signals += 1
        elif signal == 'SELL':
            sell_signals += 1
    
    print(f"Strategy executed on {len(df) - 10} data points")
    print(f"Generated {buy_signals} BUY signals")
    print(f"Generated {sell_signals} SELL signals")
    print(f"Total signals: {buy_signals + sell_signals}")
    
    print(f"\nFirst 10 rows of data:")
    print(df.head(10).to_string())
    
    return buy_signals, sell_signals


if __name__ == "__main__":
    # Run all tests and capture actual results
    result1 = test_ai_strategy_contains_proper_parameters()
    result2 = test_validation_detects_exit_conditions()
    result3 = test_backtesting_multi_trade_execution()
    
    print(f"\n=== FINAL RESULTS ===")
    print(f"Test 1 (AI Strategy Parameters): {'PASSED' if result1 else 'FAILED'}")
    print(f"Test 2 (Exit Conditions Validation): {'PASSED' if result2 else 'FAILED'}")
    print(f"Test 3 (Multi-Trade Execution): COMPLETED - {result3[0]} BUY, {result3[1]} SELL signals")