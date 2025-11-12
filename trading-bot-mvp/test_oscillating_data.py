"""
Test the backtesting engine with oscillating data to ensure both BUY and SELL signals work
"""
import pandas as pd
import numpy as np
from datetime import datetime
from app.ai.gemini_client import GeminiClient
from app.ai.strategy_generator import StrategyGenerator
from app.backtesting.engine import BacktestingEngine
from app.data.fetcher import DataFetcher

def test_oscillating_strategy():
    """Test with oscillating price data to ensure both BUY and SELL signals work"""
    print("Testing with oscillating price data...")
    
    # Create oscillating price data to generate both BUY and SELL signals
    np.random.seed(42)
    num_points = 300
    dates = pd.date_range(start='2023-01-01', periods=num_points, freq='1H')
    
    # Create oscillating price data that will trigger both RSI oversold and overbought
    base_price = 40000
    prices = [base_price]
    
    # Create a price pattern that oscillates between oversold and overbought RSI
    for i in range(1, num_points):
        # Create oscillating pattern with some noise
        trend = np.sin(i / 20) * 0.05  # Slow oscillation that creates RSI swings
        noise = np.random.normal(0, 0.005)  # Small random noise
        change = trend + noise
        new_price = prices[-1] * (1 + change)
        
        # Occasionally add sharp moves to trigger RSI extremes
        if i % 40 == 0:  # Every 40th point, create a sharp correction
            new_price = new_price * 0.95  # 5% drop to create oversold
        elif i % 40 == 20:  # Midway through, create a rise
            new_price = new_price * 1.03  # 3% rise to create overbought
        
        prices.append(new_price)
    
    df = pd.DataFrame({
        'timestamp': [int(d.timestamp() * 1000) for d in dates],
        'open': prices,
        'high': [p * (1 + abs(np.random.normal(0, 0.002))) for p in prices],
        'low': [p * (1 - abs(np.random.normal(0, 0.002))) for p in prices],
        'close': prices,
        'volume': [np.random.randint(100, 1000) for _ in range(num_points)]
    })
    
    print(f"Created oscillating data: {len(df)} rows")
    print(f"Price range: ${df['close'].min():.2f} - ${df['close'].max():.2f}")
    
    # Generate a simple RSI strategy
    print("\nGenerating RSI strategy...")
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 (oversold) and sells when RSI is above 70 (overbought)"
    
    try:
        strategy_info = generator.generate_strategy(description)
        generated_code = strategy_info['code']
        print(f"Strategy generated: {strategy_info['name']}")
    except Exception as e:
        print(f"Error generating strategy: {e}")
        return
    
    # Parse and initialize the strategy
    try:
        namespace = {}
        exec(generated_code, namespace)
        
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break
        
        if not strategy_class:
            print("ERROR: No valid strategy class found")
            return
            
        strategy = strategy_class()
        print(f"Strategy initialized with params: {getattr(strategy, 'params', {})}")
        
    except Exception as e:
        print(f"Error parsing strategy: {e}")
        return
    
    # Run the backtest
    print("\nRunning backtest on oscillating data...")
    try:
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(df=df, initial_capital=10000)
        
        print(f"Backtest completed!")
        print(f"Total trades: {len(results['trades'])}")
        print(f"Initial capital: ${results['initial_capital']:,.2f}")
        print(f"Final balance: ${results['final_balance']:,.2f}")
        print(f"Total return percentage: {results['total_return_pct']:.2f}%")
        print(f"Win rate: {results['metrics']['win_rate']:.2f}%")
        
        # Analyze the trades
        trades = results['trades']
        buy_trades = [t for t in trades if t['side'] == 'BUY']
        sell_trades = [t for t in trades if t['side'] == 'SELL']
        
        print(f"\nBUY trades: {len(buy_trades)}")
        print(f"SELL trades: {len(sell_trades)}")
        
        print(f"\nDetailed trade analysis:")
        for i, trade in enumerate(trades):
            print(f"  {i+1}. {trade['side']} @ ${trade['entry_price']:.2f} -> "
                  f"${trade['exit_price']:.2f}, P&L: ${trade['pnl']:.2f} ({trade['pnl_pct']:.2f}%)")
                  
        if len(trades) == 0:
            print("\nNo trades were executed - this could indicate an issue")
        elif len(sell_trades) == 0:
            print("\nNo SELL trades executed - RSI might not have reached overbought levels")
        elif len(buy_trades) == 0:
            print("\nNo BUY trades executed - RSI might not have reached oversold levels")
        else:
            print(f"\nSUCCESS: Both BUY and SELL trades executed! The robust exit system is working.")
        
    except Exception as e:
        print(f"Error running backtest: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_oscillating_strategy()