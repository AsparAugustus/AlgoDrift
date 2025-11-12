"""
Test what's causing validation failure
"""
from app.strategies.validation import validate_strategy_comprehensive

def test_validation_failure():
    test_strategy_code = '''
import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        self.params = {
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'atr_period': 14,
            'risk_percentage': 0.01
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
    
    print("Testing comprehensive validation...")
    result = validate_strategy_comprehensive(test_strategy_code)
    
    print(f"Overall valid: {result['overall_valid']}")
    print(f"Syntax valid: {result['syntax_valid']}")
    print(f"Execution valid: {result['execution_valid']}")
    
    # Check the additional validation components
    if 'multi_trade_validation' in result:
        multi_result = result['multi_trade_validation']
        print(f"Multi-trade validation: {multi_result.get('is_valid', 'N/A')}")
        print(f"Multi-trade issues: {multi_result.get('issues', [])}")
    
    if 'robustness_validation' in result:
        robust_result = result['robustness_validation']
        print(f"Robustness validation: {robust_result.get('is_robust', 'N/A')}")
        print(f"Robustness issues: {robust_result.get('issues', [])}")
    
    print(f"Full result keys: {list(result.keys())}")

if __name__ == "__main__":
    test_validation_failure()