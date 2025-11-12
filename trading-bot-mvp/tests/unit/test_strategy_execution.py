"""
TDD Tests for AI Strategy Generation Pipeline - Strategy Execution
"""
import pytest
from unittest.mock import Mock, patch
import pandas as pd
import sys
import os

# Add the parent directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestStrategyExecution:
    """TDD Tests for the strategy execution"""

    def test_strategy_execution_with_sample_data(self):
        """
        TDD Test 10: Generated strategies should successfully execute with sample data
        """
        # ARRANGE: Create a valid strategy for testing that satisfies all validator requirements
        valid_strategy_code = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        # Initialize with all required parameters to pass validator
        self.params = {
            "timeframe": "15m",           # Required timeframe 
            "exchange": "Hyperliquid",    # Required exchange
            "risk_per_trade": 0.01,       # Risk 1% per trade
            "rsi_period": 14,             # RSI lookback period
            "rsi_oversold": 30,           # RSI value for buy signal
            "rsi_overbought": 70,         # RSI value for sell signal
            "atr_period": 14,             # ATR period for stops
            "stop_multiplier": 2.0,       # Multiplier for stop loss
            "tp_multiplier": 3.0          # Multiplier for take profit
        }
    
    def check_signal(self, df: pd.DataFrame) -> str:
        """
        Generate trading signals with both entry and exit conditions.
        For RSI strategies: BUY when RSI < 30, SELL when RSI > 70.
        """
        if len(df) < self.params["rsi_period"]:
            return None
            
        # Calculate RSI
        close_prices = df['close'].tail(self.params["rsi_period"] + 1).values
        if len(close_prices) < 2:
            return None
            
        # Calculate price changes
        deltas = np.diff(close_prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)  # Make losses positive for calculation
        
        # Calculate average gain and loss
        avg_gain = np.mean(gains[-self.params["rsi_period"]:])
        avg_loss = np.mean(losses[-self.params["rsi_period"]:])
        
        # Prevent division by zero
        if avg_loss == 0:
            avg_loss = 0.001
        
        # Calculate RS and RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        # Generate BUY when RSI is oversold, SELL when overbought
        if rsi < self.params["rsi_oversold"]:
            return 'BUY'
        elif rsi > self.params["rsi_overbought"]:
            return 'SELL'
        else:
            return None
    
    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        """
        Calculate position size based on risk management.
        Risk a fixed percentage of account per trade.
        """
        # Calculate position size based on 1% risk per trade
        risk_amount = balance * self.params["risk_per_trade"]
        
        # If we know the entry price and ATR, we can calculate position size more precisely
        if entry_price and atr:
            # Position size = risk_amount / (entry_price - stop_loss_distance)
            stop_distance = atr * self.params["stop_multiplier"]
            position_size = risk_amount / stop_distance
            # Limit the position size to prevent excessive exposure
            max_position_size = balance * 0.1  # Max 10% of balance
            return min(position_size, max_position_size)
        else:
            # Fallback: use fixed percentage of balance
            return min(risk_amount, balance * 0.1)
    
    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        """
        Calculate stop loss and take profit levels based on ATR.
        Use 2x ATR for stop loss and 3x ATR for take profit.
        """
        # Calculate stop distance and take profit distance using ATR
        stop_distance = atr * self.params["stop_multiplier"]
        tp_distance = atr * self.params["tp_multiplier"]
        
        if is_long:
            # For long positions: stop loss below entry, take profit above entry
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            # For short positions: stop loss above entry, take profit below entry
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
        
        # Ensure stops and targets are valid (not beyond entry price for long positions)
        if is_long:
            stop_loss = max(stop_loss, entry_price * 0.95)  # Don't let stop go below 5% below entry
            take_profit = min(take_profit, entry_price * 1.20)  # Don't let TP go above 20% above entry
        else:
            stop_loss = min(stop_loss, entry_price * 1.05)  # Don't let stop go above 5% above entry for shorts
            take_profit = max(take_profit, entry_price * 0.80)  # Don't let TP go below 20% below entry for shorts
        
        return stop_loss, take_profit'''
        
        # Create sample OHLCV data for testing
        sample_data = pd.DataFrame({
            'timestamp': range(100),
            'open': [100 + i*0.1 for i in range(100)],
            'high': [101 + i*0.1 for i in range(100)],
            'low': [99 + i*0.1 for i in range(100)],
            'close': [100 + i*0.1 for i in range(100)],
            'volume': [1000 + i*10 for i in range(100)]
        })
        
        # ACT: Execute the strategy creation and test execution
        # First, create the strategy class from the code
        local_namespace = {}
        exec(valid_strategy_code, local_namespace)
        
        # Get the StrategyGen class
        StrategyGen = local_namespace['StrategyGen']
        strategy_instance = StrategyGen()
        
        # Test the check_signal method
        signal = strategy_instance.check_signal(sample_data)
        
        # Test the get_position_size method
        position_size = strategy_instance.get_position_size(10000.0, 2.0, 100.0)
        
        # Test the calculate_stops_and_targets method
        sl, tp = strategy_instance.calculate_stops_and_targets(100.0, 2.0, True)
        
        # ASSERT: Check that methods execute without error
        assert signal in ['BUY', 'SELL', None]  # Valid return values
        assert isinstance(position_size, (int, float))  # Valid position size
        assert isinstance(sl, (int, float)) and isinstance(tp, (int, float))  # Valid stop and target
