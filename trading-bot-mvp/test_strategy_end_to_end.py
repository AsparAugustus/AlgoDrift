"""
End-to-end test for strategy creation, validation, and backtesting
"""
import pandas as pd
import numpy as np
from datetime import datetime
from app.ai.gemini_client import GeminiClient
from app.ai.strategy_generator import StrategyGenerator
from app.backtesting.engine import BacktestingEngine
from app.data.fetcher import DataFetcher
from app.strategies.multi_trade_validator import validate_multi_trade_potential
from app.strategies.robustness_validator import validate_strategy_robustness
from app.strategies.validation import validate_strategy_comprehensive
from app.strategies.manual_validator import StrategyValidatorService

def test_strategy_generation_and_backtest():
    """Test the complete pipeline from strategy generation to backtesting"""
    print("Starting end-to-end strategy test...")
    
    # Step 1: Generate a strategy using the AI
    print("\n1. Generating strategy with AI...")
    generator = StrategyGenerator()
    
    # Use a simple strategy description to test
    description = """
    Create a simple RSI-based mean reversion strategy for BTC/USDT.
    When RSI is below 30 (oversold), buy. When RSI is above 70 (overbought), sell.
    Use 14-period RSI. Enter position when signal occurs, exit when opposite signal occurs.
    """
    
    try:
        strategy_info = generator.generate_strategy(description)
        print(f"Strategy generated successfully: {strategy_info['name']}")
        print(f"Parameters: {strategy_info['params']}")
    except Exception as e:
        print(f"Error generating strategy: {e}")
        return None
    
    generated_code = strategy_info['code']
    print(f"Generated code length: {len(generated_code)} characters")
    
    # Step 2: Validate the strategy comprehensively
    print("\n2. Validating strategy comprehensively...")
    validation_result = validate_strategy_comprehensive(generated_code)
    
    print(f"Overall valid: {validation_result['overall_valid']}")
    print(f"Syntax valid: {validation_result['syntax_valid']}")
    print(f"Execution valid: {validation_result['execution_valid']}")
    
    # Check multi-trade validation
    if 'multi_trade_validation' in validation_result:
        multi_result = validation_result['multi_trade_validation']
        print(f"Multi-trade validation - is_valid: {multi_result['is_valid']}")
        print(f"Multi-trade validation - trades_count: {multi_result.get('trades_count', 0)}")
        print(f"Issues: {multi_result.get('issues', [])}")
    
    # Check robustness validation
    if 'robustness_validation' in validation_result:
        robustness_result = validation_result['robustness_validation']
        print(f"Robustness validation - is_robust: {robustness_result['is_robust']}")
        print(f"Robustness issues: {robustness_result.get('issues', [])}")
    
    # Step 3: Manual validation and fix
    print("\n3. Manual validation and fixing...")
    manual_validator = StrategyValidatorService()
    manual_result = manual_validator.validate_strategy_manually(generated_code)
    print(f"Manual validation - is_valid: {manual_result['is_valid']}")
    print(f"Issues found: {len(manual_result['issues'])}")
    if manual_result['issues']:
        print(f"Issues: {manual_result['issues']}")
    
    if not manual_result['is_valid']:
        print("Fixing strategy...")
        fixed_code = manual_validator.fix_common_issues(generated_code)
        
        # Re-validate the fixed code
        manual_result = manual_validator.validate_strategy_manually(fixed_code)
        print(f"After fix - is_valid: {manual_result['is_valid']}")
        print(f"Issues after fix: {len(manual_result['issues'])}")
        generated_code = fixed_code
    
    # Step 4: Parse the strategy class
    print("\n4. Parsing and initializing strategy...")
    try:
        # Create a namespace to execute the strategy code
        namespace = {}
        exec(generated_code, namespace)

        # Find the strategy class in the namespace
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break

        if not strategy_class:
            print("ERROR: No valid strategy class found in code")
            print("Names in namespace:", list(namespace.keys()))
            return None

        print(f"Found strategy class: {strategy_class.__name__}")
        
        # Initialize the strategy
        strategy = strategy_class()
        print(f"Strategy initialized with params: {getattr(strategy, 'params', {})}")
        
    except Exception as e:
        print(f"Error parsing strategy: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    # Step 5: Fetch test data and run backtest
    print("\n5. Fetching test data and running backtest...")
    fetcher = DataFetcher()
    
    try:
        # Fetch some data for testing (using BTC/USDT, 1h timeframe)
        print("Fetching OHLCV data...")
        df = fetcher.get_ohlcv(
            symbol='BTC/USDT',
            timeframe='1h',
            limit=200  # Get enough data for testing
        )
        
        print(f"Data fetched: {len(df)} rows")
        print(f"Data columns: {list(df.columns)}")
        print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        if df.empty:
            print("ERROR: No data fetched")
            return None
            
    except Exception as e:
        print(f"Error fetching data: {e}")
        # Create synthetic data for testing
        print("Creating synthetic data for testing...")
        np.random.seed(42)  # For reproducible results
        dates = pd.date_range(start='2023-01-01', periods=200, freq='1H')
        
        # Create price data with multiple oscillations to trigger various RSI conditions
        base_price = 40000
        prices = [base_price]
        
        for i in range(1, 200):
            # Create oscillating price pattern that will trigger RSI signals
            trend = np.sin(i / 10) * 0.02  # Slow oscillation
            noise = np.random.normal(0, 0.005)  # Small random noise
            change = trend + noise
            new_price = prices[-1] * (1 + change)
            prices.append(new_price)
        
        # Add some sharp moves that would trigger RSI signals
        for i in [25, 50, 75, 100, 125, 150, 175]:
            if i < len(prices):
                # Create a sharp move that should trigger RSI
                if i % 50 == 25:  # Every 50 starting at 25
                    prices[i] = prices[i-1] * 0.97  # Sharp drop for oversold
                else:
                    prices[i] = prices[i-1] * 1.03  # Sharp rise for overbought
        
        df = pd.DataFrame({
            'timestamp': [int(d.timestamp() * 1000) for d in dates],
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.002))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.002))) for p in prices],
            'close': prices,
            'volume': [np.random.randint(100, 1000) for _ in range(200)]
        })
        
        print(f"Synthetic data created: {len(df)} rows")
    
    # Step 6: Run backtest
    print("\n6. Running backtest...")
    try:
        engine = BacktestingEngine(strategy)
        print(f"Backtesting engine initialized with strategy params: {strategy.params}")
        
        backtest_results = engine.run_backtest(
            df=df,
            initial_capital=10000,
            commission=0.001  # 0.1% commission
        )
        
        print(f"Backtest completed!")
        print(f"Total trades: {len(backtest_results['trades'])}")
        print(f"Initial capital: ${backtest_results['initial_capital']:,.2f}")
        print(f"Final balance: ${backtest_results['final_balance']:,.2f}")
        print(f"Total return: ${backtest_results['total_return']:,.2f}")
        print(f"Total return percentage: {backtest_results['total_return_pct']:.2f}%")
        print(f"Win rate: {backtest_results['metrics']['win_rate']:.2f}%")
        print(f"Profit factor: {backtest_results['metrics']['profit_factor']:.2f}")
        
        # Detailed trade analysis
        trades = backtest_results['trades']
        print(f"\nTrade details ({len(trades)} total):")
        for i, trade in enumerate(trades):
            print(f"  Trade {i+1}: {trade['side']} @ ${trade['entry_price']:.2f} -> "
                  f"${trade['exit_price']:.2f}, P&L: ${trade['pnl']:.2f} ({trade['pnl_pct']:.2f}%)")
        
        if len(trades) <= 1:
            print("\n!!! PROBLEM: Only one or no trades were executed !!!")
            print("This confirms the issue you're experiencing.")
            
            # Check what might be happening
            print("\nAnalyzing potential causes:")
            print(f"- Strategy params: {strategy.params}")
            print(f"- Data timeframe: {df.iloc[1]['timestamp'] - df.iloc[0]['timestamp']} ms intervals")
            print("- Checking if signal function works correctly...")
            
            # Test the signal function on sample data
            try:
                sample_data = df.head(50)  # First 50 rows
                for idx, row in sample_data.iterrows():
                    temp_df = df.iloc[:idx+1]
                    try:
                        signal = strategy.check_signal(temp_df) 
                        if signal:
                            print(f"  Signal at index {idx}: {signal}")
                    except Exception as e:
                        print(f"  Error at index {idx}: {e}")
                        break
            except Exception as e:
                print(f"Error testing signal function: {e}")
        
        return backtest_results
        
    except Exception as e:
        print(f"Error running backtest: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_strategy_generation_and_backtest()