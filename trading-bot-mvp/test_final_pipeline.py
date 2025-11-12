"""
Test the full pipeline with proper parameters that pass all validations
"""
import pandas as pd
import numpy as np
from datetime import datetime

from app.backtesting.engine import BacktestingEngine
from app.strategies.validation import validate_strategy_comprehensive

def generate_oscillating_data(num_points=200, base_price=40000):
    """Generate oscillating price data that should trigger multiple RSI signals"""
    np.random.seed(42)
    dates = pd.date_range(start='2023-01-01', periods=num_points, freq='1H')
    
    # Create price data that oscillates to trigger both oversold and overbought conditions
    prices = [base_price]
    
    for i in range(1, num_points):
        # Create a pattern that will move through RSI ranges
        # Slow oscillation combined with some noise
        trend = np.sin(i / 10) * 0.05  # This creates cycles that affect RSI
        noise = np.random.normal(0, 0.005)  # Small random noise
        change = trend + noise
        new_price = prices[-1] * (1 + change)
        
        prices.append(new_price)
    
    df = pd.DataFrame({
        'timestamp': [int(d.timestamp() * 1000) for d in dates],
        'open': prices,
        'high': [p * (1 + abs(np.random.normal(0, 0.002))) for p in prices],
        'low': [p * (1 - abs(np.random.normal(0, 0.002))) for p in prices],
        'close': prices,
        'volume': [np.random.randint(100, 1000) for _ in range(num_points)]
    })
    
    return df

def test_strategy_with_all_params():
    """Test with a strategy that has all required params to pass validation"""
    print("=== TESTING STRATEGY WITH ALL REQUIRED PARAMS ===")
    
    # Strategy code with all required parameters
    test_strategy_code = '''
import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        self.params = {
            'timeframe': '15m',
            'exchange': 'Hyperliquid',
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'atr_period': 14,
            'risk_percentage': 0.01,
            'stop_loss_pct': -0.02,
            'take_profit_pct': 0.03,
            'max_hold_candles': 20
        }

    def check_signal(self, df: pd.DataFrame) -> str:
        """Generate signals based on RSI"""
        if len(df) < self.params['rsi_period']:
            return None

        # Calculate RSI
        close = df['close']
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.params['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.params['rsi_period']).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        if current_rsi < self.params['rsi_oversold']:
            return 'BUY'
        elif current_rsi > self.params['rsi_overbought']:
            return 'SELL'
        else:
            return None

    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        """Calculate position size based on risk management"""
        return min(balance * 0.01, balance / 10)  # Risk 1% of balance

    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        """Calculate stop loss and take profit levels"""
        stop_distance = atr * 2.0
        tp_distance = atr * 3.0
        
        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
            
        return stop_loss, take_profit
'''
    
    print("Step 1: Testing strategy validation")
    
    # Validate the strategy
    validation_result = validate_strategy_comprehensive(test_strategy_code)
    print(f"✅ Overall valid: {validation_result['overall_valid']}")
    print(f"   Syntax valid: {validation_result['syntax_valid']}")
    print(f"   Execution valid: {validation_result['execution_valid']}")
    
    # Debug the additional validations
    if 'multi_trade_validation' in validation_result:
        print(f"   Multi-trade validation: {validation_result['multi_trade_validation'].get('is_valid', 'N/A')}")
    
    if 'robustness_validation' in validation_result:
        print(f"   Robustness validation: {validation_result['robustness_validation'].get('is_robust', 'N/A')}")
        if not validation_result['robustness_validation'].get('is_robust'):
            print(f"   Robustness issues: {validation_result['robustness_validation'].get('issues', [])}")
    
    if not validation_result['overall_valid']:
        print("❌ Strategy failed validation")
        return False
    
    print("\nStep 2: Strategy Parsing")
    
    # Parse and initialize the strategy
    try:
        namespace = {}
        exec(test_strategy_code, namespace)
        
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break
        
        if not strategy_class:
            print("❌ No valid strategy class found")
            return False
            
        strategy = strategy_class()
        print(f"✅ Strategy parsed and initialized: {strategy_class.__name__}")
        print(f"   Has check_signal: {hasattr(strategy, 'check_signal')}")
        print(f"   Has get_position_size: {hasattr(strategy, 'get_position_size')}")
        print(f"   Has calculate_stops_and_targets: {hasattr(strategy, 'calculate_stops_and_targets')}")
        print(f"   Params: {getattr(strategy, 'params', {})}")
        
    except Exception as e:
        print(f"❌ Error parsing strategy: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\nStep 3: Backtesting with Oscillating Data")
    
    # Create oscillating test data that should trigger multiple signals
    print("   Generating oscillating test data...")
    df = generate_oscillating_data()
    print(f"   Data shape: {df.shape}")
    print(f"   Price range: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
    
    # Run backtest
    print("   Running backtest...")
    try:
        engine = BacktestingEngine(strategy)
        print(f"   Engine strategy params: {strategy.params}")
        backtest_results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"\nStep 4: Backtest Results")
        print(f"✅ Backtest completed!")
        print(f"   Total trades: {len(backtest_results['trades'])}")
        print(f"   Initial capital: ${backtest_results['initial_capital']:,.2f}")
        print(f"   Final balance: ${backtest_results['final_balance']:,.2f}")
        print(f"   Total return: {backtest_results['total_return_pct']:.2f}%")
        print(f"   Win rate: {backtest_results['metrics']['win_rate']:.2f}%")
        print(f"   Profit factor: {backtest_results['metrics']['profit_factor']:.2f}")
        
        # Check for multiple trades - this is the key test
        if len(backtest_results['trades']) > 1:
            print(f"\n🎉 SUCCESS: Generated {len(backtest_results['trades'])} trades (more than 1)!")
            print("   This confirms the strategy can exit positions and enter new ones.")
            
            # Show trade details
            print(f"\nTrade details:")
            for i, trade in enumerate(backtest_results['trades'][:10]):  # Show first 10
                print(f"   {i+1}. {trade['side']} @ ${trade['entry_price']:.2f} -> "
                      f"${trade['exit_price']:.2f}, P&L: ${trade['pnl']:.2f} ({trade['pnl_pct']:.2f}%)")
            
            if len(backtest_results['trades']) > 10:
                print(f"   ... and {len(backtest_results['trades']) - 10} more trades")
                
            return True
        else:
            print(f"\n⚠️  ISSUE: Only {len(backtest_results['trades'])} trade generated.")
            print("   This suggests the strategy may not be properly exiting positions.")
            
            if len(backtest_results['trades']) == 0:
                print("   No trades were executed at all.")
            else:
                trade = backtest_results['trades'][0]
                print(f"   Single trade: {trade['side']} @ ${trade['entry_price']:.2f} -> "
                      f"${trade['exit_price']:.2f}, P&L: ${trade['pnl']:.2f}")
            
            return False
            
    except Exception as e:
        print(f"❌ Error running backtest: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_strategy_with_all_params()
    print(f"\n=== TEST RESULT: {'SUCCESS' if success else 'FAILURE'} ===")
    
    if success:
        print("🎉 Strategy validation and backtesting PASSED!")
        print("   The system can process strategies and generate multiple trades.")
    else:
        print("❌ Strategy validation or backtesting FAILED!")
        print("   There are still issues with the system.")