from typing import Dict, Any, List, Tuple
import pandas as pd
import numpy as np
import logging
from app.strategies.validation import validate_strategy_code
from app.backtesting.engine import BacktestingEngine
from app.utils.indicators import Indicators

logger = logging.getLogger(__name__)

class MultiTradeValidator:
    """Validates that a strategy can generate multiple trades, not just one"""

    def __init__(self):
        pass

    def validate_multi_trade_potential(self, strategy_code: str) -> Dict[str, Any]:
        """
        Creates synthetic data and tests if the strategy can generate multiple trades
        
        Args:
            strategy_code: The strategy code to validate
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'is_valid': True,
            'issues': [],
            'suggestions': [],
            'trades_count': 0,
            'message': ""
        }
        
        # Validate syntax first
        syntax_result = validate_strategy_code(strategy_code)
        if not syntax_result['overall_valid']:
            results['is_valid'] = False
            results['issues'].append("Strategy code has syntax or execution issues")
            return results

        try:
            # Create synthetic OHLCV data with multiple potential entry/exit points
            df = self._create_synthetic_data()
            
            # Execute the strategy code in a namespace
            namespace = {}
            exec(strategy_code, namespace)

            # Find the strategy class in the namespace
            strategy_class = None
            for name, obj in namespace.items():
                if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                    strategy_class = obj
                    break

            if not strategy_class:
                results['is_valid'] = False
                results['issues'].append("No valid strategy class found in code")
                return results

            # Initialize the strategy
            strategy = strategy_class()
            
            # Run a quick test with the backtesting engine
            engine = BacktestingEngine(strategy)
            test_results = engine.run_backtest(df, initial_capital=10000)
            
            trade_count = len(test_results.get('trades', []))
            results['trades_count'] = trade_count
            
            if trade_count <= 1:
                results['is_valid'] = False
                results['issues'].append(f"Strategy only generated {trade_count} trade(s), which may indicate limited exit conditions")
                results['suggestions'].append(
                    "Ensure the strategy has multiple entry/exit conditions and can handle opposite signals"
                )
            else:
                results['message'] = f"Strategy successfully generated {trade_count} trades on synthetic data"
            
        except Exception as e:
            logger.error(f"Error in multi-trade validation: {e}")
            results['is_valid'] = False
            results['issues'].append(f"Error during multi-trade validation: {str(e)}")
        
        return results

    def _create_synthetic_data(self) -> pd.DataFrame:
        """
        Create synthetic OHLCV data that should trigger multiple entry and exit signals
        """
        # Create 200 data points that simulate market fluctuations
        np.random.seed(42)  # For reproducible results
        dates = pd.date_range(start='2023-01-01', periods=200, freq='1H')
        
        # Create prices that go up and down multiple times, triggering various signals
        base_price = 40000  # Starting price
        prices = [base_price]
        
        for i in range(1, 200):
            # Random walk with mean reversion tendency
            change_percent = np.random.normal(0, 0.02)  # 2% daily volatility
            new_price = prices[-1] * (1 + change_percent)
            
            # Add some mean reversion to create multiple crossing points
            if new_price > base_price * 1.05:
                # If price is significantly above base, add some downward pressure
                new_price *= 0.995
            elif new_price < base_price * 0.95:
                # If price is significantly below base, add some upward pressure
                new_price *= 1.005
                
            prices.append(new_price)
        
        # Add some volatility to create RSI swings
        for i in range(len(prices)):
            if i % 20 == 0:  # Every 20th point, create a larger swing
                prices[i] *= (1 + np.random.choice([-0.03, 0.03]))  # 3% swing
        
        # Create OHLCV data
        open_prices = prices
        high_prices = [p * (1 + abs(np.random.normal(0, 0.005))) for p in prices]  # High is slightly above
        low_prices = [p * (1 - abs(np.random.normal(0, 0.005))) for p in prices]   # Low is slightly below
        close_prices = prices  # Close is the actual price value
        volumes = [np.random.randint(100, 1000) for _ in range(200)]  # Random volumes
        
        df = pd.DataFrame({
            'timestamp': [int(d.timestamp() * 1000) for d in dates],  # Timestamp in milliseconds
            'open': open_prices,
            'high': high_prices,
            'low': low_prices,
            'close': close_prices,
            'volume': volumes
        })
        
        return df

def validate_multi_trade_potential(strategy_code: str) -> Dict[str, Any]:
    """
    Convenience function to validate multi-trade potential of a strategy
    
    Args:
        strategy_code: The strategy code to validate
        
    Returns:
        Dictionary with validation results
    """
    validator = MultiTradeValidator()
    return validator.validate_multi_trade_potential(strategy_code)