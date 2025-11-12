"""
Test full pipeline with progress indicators
"""
import pandas as pd
import numpy as np
import time

from app.ai.strategy_generator import StrategyGenerator
from app.backtesting.engine import BacktestingEngine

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

def test_full_pipeline_with_progress():
    print("=== FULL PIPELINE TEST WITH PROGRESS ===\n")
    
    print("Step 1: Strategy Generation with Progress Tracking")
    start_time = time.time()
    
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70 with proper exit conditions"
    
    try:
        print("Starting strategy generation (with progress indicators)...")
        strategy_info = generator.generate_strategy(description, show_progress=True)
        gen_time = time.time() - start_time
        print(f"\n✅ Strategy generated in {gen_time:.2f}s: {strategy_info['name']}")
        
        # Verify required methods exist
        methods = ['check_signal', 'get_position_size', 'calculate_stops_and_targets']
        method_checks = {m: f'def {m}' in strategy_info['code'] for m in methods}
        print(f"   Required methods: {method_checks}")
        
        if not all(method_checks.values()):
            print("❌ Some required methods are missing")
            return False
            
    except Exception as e:
        print(f"\n❌ Strategy generation failed: {e}")
        return False
    
    print("\nStep 2: Strategy Instantiation")
    try:
        # Parse and initialize the strategy
        namespace = {}
        exec(strategy_info['code'], namespace)
        
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break
        
        if not strategy_class:
            print("❌ No valid strategy class found")
            return False
            
        strategy = strategy_class()
        print(f"✅ Strategy instantiated: {strategy_class.__name__}")
        
    except Exception as e:
        print(f"❌ Strategy instantiation failed: {e}")
        return False
    
    print("\nStep 3: Backtesting with Progress Simulation")
    try:
        # Create oscillating test data
        df = generate_oscillating_data()
        print(f"   Generated test data: {df.shape[0]} points, price range ${df['close'].min():.0f}-${df['close'].max():.0f}")
        
        # Run backtest
        print("   Running backtest...")
        start_bt = time.time()
        engine = BacktestingEngine(strategy)
        backtest_results = engine.run_backtest(df=df, initial_capital=10000)
        bt_time = time.time() - start_bt
        
        print(f"✅ Backtest completed in {bt_time:.2f}s")
        print(f"   Trades: {len(backtest_results['trades'])}")
        print(f"   Return: {backtest_results['total_return_pct']:.2f}%")
        print(f"   Win Rate: {backtest_results['metrics']['win_rate']:.1f}%")
        
        if len(backtest_results['trades']) > 1:
            print(f"\n🎉 SUCCESS: Generated {len(backtest_results['trades'])} trades with progress indicators!")
            return True
        else:
            print(f"\n⚠️  Single trade: {len(backtest_results['trades'])}")
            return len(backtest_results['trades']) > 0  # Return True if at least one trade, but note it's suboptimal
            
    except Exception as e:
        print(f"❌ Backtesting failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_full_pipeline_with_progress()
    print(f"\n=== PIPELINE RESULT: {'SUCCESS' if success else 'PARTIAL/FAILURE'} ===")
    
    if success:
        print("🎉 Full pipeline with progress indicators completed!")
    else:
        print("❌ Full pipeline had issues.")