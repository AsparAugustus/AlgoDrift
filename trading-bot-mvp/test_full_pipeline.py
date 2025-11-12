"""
Full pipeline test: AI strategy creation -> validation -> fix -> backtest
Testing to ensure multiple trades are generated, not just one
"""
import pandas as pd
import numpy as np
from datetime import datetime

from app.ai.strategy_generator import StrategyGenerator
from app.backtesting.engine import BacktestingEngine
from app.data.fetcher import DataFetcher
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

def test_full_pipeline():
    print("=== FULL PIPELINE TEST ===")
    print("Step 1: AI Strategy Generation")
    
    # Generate a strategy using AI
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 (oversold) and sells when RSI is above 70 (overbought)"
    
    try:
        strategy_info = generator.generate_strategy(description)
        print(f"✅ Strategy generated: {strategy_info['name']}")
        print(f"   Parameters: {strategy_info['params']}")
    except Exception as e:
        print(f"❌ Error generating strategy: {e}")
        return False
    
    print("\nStep 2: Strategy Validation")
    
    # Validate the strategy
    validation_result = validate_strategy_comprehensive(strategy_info['code'])
    print(f"✅ Overall valid: {validation_result['overall_valid']}")
    print(f"   Syntax valid: {validation_result['syntax_valid']}")
    print(f"   Execution valid: {validation_result['execution_valid']}")
    
    if not validation_result['overall_valid']:
        print("❌ Strategy failed validation")
        return False
    
    print("\nStep 3: Strategy Parsing and Setup")
    
    # Parse and initialize the strategy
    try:
        namespace = {}
        exec(strategy_info['code'], namespace)
        
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break
        
        if not strategy_class:
            print("❌ No valid strategy class found after generation")
            return False
            
        strategy = strategy_class()
        print(f"✅ Strategy initialized: {strategy_class.__name__}")
        print(f"   Has check_signal: {hasattr(strategy, 'check_signal')}")
        print(f"   Has get_position_size: {hasattr(strategy, 'get_position_size')}")
        print(f"   Has calculate_stops_and_targets: {hasattr(strategy, 'calculate_stops_and_targets')}")
        
    except Exception as e:
        print(f"❌ Error parsing strategy: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\nStep 4: Backtesting with Oscillating Data")
    
    # Create oscillating test data that should trigger multiple signals
    print("   Generating oscillating test data...")
    df = generate_oscillating_data()
    print(f"   Data shape: {df.shape}")
    print(f"   Price range: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
    
    # Run backtest
    print("   Running backtest...")
    try:
        engine = BacktestingEngine(strategy)
        backtest_results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"\nStep 5: Backtest Results")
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
    success = test_full_pipeline()
    print(f"\n=== PIPELINE RESULT: {'SUCCESS' if success else 'FAILURE'} ===")
    
    if success:
        print("🎉 Full pipeline test PASSED - Strategy generates multiple trades!")
    else:
        print("❌ Full pipeline test FAILED - Strategy needs fixes")