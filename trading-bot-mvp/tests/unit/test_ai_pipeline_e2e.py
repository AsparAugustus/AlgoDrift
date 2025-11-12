"""
TDD Tests for AI Strategy Generation Pipeline - End-to-End
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
import sys
import os

# Add the parent directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.ai.strategy_generator import StrategyGenerator
from app.ai.gemini_client import GeminiClient
from app.strategies.storage import StrategyStorage


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def mock_gemini_client():
    """Mock Gemini client to avoid actual API calls"""
    with patch('app.ai.gemini_client.GeminiClient') as mock_class:
        mock_instance = Mock()
        mock_class.return_value = mock_instance
        # Mock the validation method to return True by default
        mock_instance.validate_strategy_code.return_value = True
        yield mock_instance


@pytest.fixture
def mock_strategy_storage():
    """Mock strategy storage"""
    with patch('app.strategies.storage.StrategyStorage') as mock_class:
        mock_instance = Mock()
        mock_class.return_value = mock_instance
        # Mock default return values
        mock_instance.save_strategy.return_value = 'test-strategy-id'
        mock_instance.list_strategies.return_value = []
        yield mock_instance


class TestAIStrategyGenerationPipelineE2E:
    """TDD Tests for the complete AI strategy generation pipeline"""
    
    def test_ai_generation_pipeline_with_valid_description(self, client, mock_gemini_client, mock_strategy_storage):
        """
        TDD Test 1: AI should generate valid strategy from natural language description
        """
        # ARRANGE: Define a simple strategy description
        strategy_description = "Buy when RSI is below 30, sell when RSI is above 70"
        
        # ARRANGE: Mock the Gemini client to return a valid strategy with proper structure
        expected_code = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        self.params = {"rsi_period": 14, "rsi_oversold": 30, "rsi_overbought": 70}
    
    def check_signal(self, df: pd.DataFrame) -> str:
        """Generate trading signals based on RSI with both entry and exit conditions"""
        if len(df) < self.params["rsi_period"]:
            return None
            
        # Calculate RSI for the last available data
        close_prices = df['close'].values[-self.params["rsi_period"]:]
        if len(close_prices) < 2:
            return None
        
        # Calculate price changes
        deltas = np.diff(close_prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.abs(np.where(deltas < 0, deltas, 0))
        
        # Calculate average gain and loss
        avg_gain = np.mean(gains[-self.params["rsi_period"]:]) if len(gains) >= self.params["rsi_period"] else 0.001
        avg_loss = np.mean(losses[-self.params["rsi_period"]:]) if len(losses) >= self.params["rsi_period"] else 0.001
        
        # Calculate RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        # Entry and exit signals
        if rsi < self.params["rsi_oversold"]:
            return 'BUY'
        elif rsi > self.params["rsi_overbought"]:
            return 'SELL'
        else:
            return None
    
    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        """Calculate position size based on risk management"""
        # Risk 1% of balance or 10% of balance, whichever is smaller
        risk_amount = balance * 0.01
        return min(risk_amount, balance * 0.1)
    
    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        """Calculate stop loss and take profit levels based on ATR"""
        # Use ATR to set dynamic stops and targets
        stop_distance = atr * 2.0  # Stop loss at 2x ATR
        tp_distance = atr * 3.0    # Take profit at 3x ATR
        
        if is_long:
            # For long positions: stop loss below entry, take profit above entry
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            # For short positions: stop loss above entry, take profit below entry
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
        
        # Ensure stops and targets are valid
        if is_long:
            stop_loss = min(stop_loss, entry_price * 0.95)  # Don't go below 5% below entry
            take_profit = max(take_profit, entry_price * 1.05)  # Don't go above 5% above entry
        else:
            stop_loss = max(stop_loss, entry_price * 1.05)  # Don't go above 5% above entry for shorts
            take_profit = min(take_profit, entry_price * 0.95)  # Don't go below 5% below entry for shorts
        
        return stop_loss, take_profit'''
        
        mock_gemini_client.generate_strategy_code.return_value = expected_code
        mock_gemini_client.validate_strategy_code.return_value = True
        mock_gemini_client.get_strategy_analysis.return_value = {
            'indicators': ['RSI'],
            'entry_conditions': ['RSI < 30'],
            'exit_conditions': ['RSI > 70'],
            'risk_management': ['1% of balance'],
            'timeframes': ['15m'],
            'markets': ['Cryptocurrency']
        }
        
        # ACT: Call the API to generate a strategy from natural language
        response = client.post("/api/strategies/from_natural_language", json={
            "description": strategy_description
        })
        
        # ASSERT: Check that the request was successful
        assert response.status_code == 201
        response_data = response.json()
        
        # ASSERT: Check that the response contains expected fields
        assert 'id' in response_data
        assert 'name' in response_data
        assert 'code' in response_data
        assert 'params' in response_data
        assert 'description' in response_data
        
        # ASSERT: Check that strategy was saved to storage
        mock_strategy_storage.save_strategy.assert_called_once()
        saved_args = mock_strategy_storage.save_strategy.call_args
        assert saved_args[1]['name'] == 'StrategyGen'  # Name from class definition
        assert expected_code in saved_args[1]['code']
        
        # ASSERT: Check that the description was preserved
        assert response_data['description'] == strategy_description

    def test_end_to_end_pipeline_with_rsi_strategy(self, client, mock_gemini_client, mock_strategy_storage):
        """
        TDD Test 9: Complete end-to-end pipeline test with a realistic RSI strategy
        """
        # ARRANGE: Define a realistic RSI strategy description
        strategy_description = "Buy when RSI drops below 30 (oversold), sell when RSI rises above 70 (overbought). Use ATR-based stops and risk 1% of balance per trade."
        
        # ARRANGE: Mock a properly formatted RSI strategy
        expected_rsi_strategy = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        # Initialize with parameters for RSI strategy
        self.params = {
            "rsi_period": 14,      # RSI lookback period
            "rsi_oversold": 30,    # RSI value for buy signal
            "rsi_overbought": 70,  # RSI value for sell signal
            "atr_period": 14,      # ATR lookback period for stops
            "risk_per_trade": 0.01, # Risk 1% per trade
            "stop_multiplier": 2.0, # Stop loss at 2x ATR
            "tp_multiplier": 3.0    # Take profit at 3x ATR
        }
    
    def check_signal(self, df: pd.DataFrame) -> str:
        """
        Generate BUY/SELL signals based on RSI with both entry and exit conditions.
        BUY when RSI < 30 (oversold), SELL when RSI > 70 (overbought).
        """
        if len(df) < self.params["rsi_period"] + 1:
            return None  # Not enough data to calculate RSI
            
        # Get the relevant closing prices
        close_prices = df['close'].tail(self.params["rsi_period"] + 1).values
        
        # Calculate price changes
        if len(close_prices) < 2:
            return None
        
        # Calculate gains and losses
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
        
        # Mock the Gemini client responses
        mock_gemini_client.generate_strategy_code.return_value = expected_rsi_strategy
        mock_gemini_client.validate_strategy_code.return_value = True
        mock_gemini_client.get_strategy_analysis.return_value = {
            'indicators': ['RSI', 'ATR'],
            'entry_conditions': ['RSI < 30'],
            'exit_conditions': ['RSI > 70'],
            'risk_management': ['1% per trade', 'ATR-based stops'],
            'timeframes': ['15m'],
            'markets': ['Cryptocurrency']
        }
        
        # ACT: Call the full pipeline - generate strategy from natural language
        response = client.post("/api/strategies/from_natural_language", json={
            "description": strategy_description
        })
        
        # ASSERT: Check successful response
        assert response.status_code == 201
        response_data = response.json()
        
        # ASSERT: Check response structure
        assert 'id' in response_data
        assert 'name' in response_data
        assert 'code' in response_data
        assert 'params' in response_data
        assert 'description' in response_data
        
        # ASSERT: Check that the description was preserved
        assert response_data['description'] == strategy_description
        
        # ASSERT: Check that the strategy name matches the class name
        assert response_data['name'] == 'StrategyGen'
        
        # ASSERT: Check that all required methods are present in the code
        code = response_data['code']
        assert 'def check_signal' in code
        assert 'def get_position_size' in code
        assert 'def calculate_stops_and_targets' in code
        
        # ASSERT: Check that the strategy has proper params initialization
        assert 'self.params' in code
        
        # ASSERT: Check that the strategy has proper imports
        assert 'import pandas as pd' in code
        assert 'import numpy as np' in code

    def test_complete_ai_generation_pipeline_with_validated_strategy(self, client, mock_gemini_client, mock_strategy_storage):
        """
        TDD Test 11: Complete AI generation pipeline test with a strategy that passes all validations
        """
        # ARRANGE: Define a comprehensive strategy description
        strategy_description = "Create a complete RSI strategy with proper exits and risk management for Hyperliquid exchange. Use 15m timeframe, risk 1% per trade, and use ATR for stops."
        
        # ARRANGE: Mock a comprehensive strategy that meets all validator requirements
        comprehensive_strategy = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        # All required parameters to pass validation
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
        BUY when RSI < 30, SELL when RSI > 70.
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
        
        # Mock the Gemini client responses
        mock_gemini_client.generate_strategy_code.return_value = comprehensive_strategy
        mock_gemini_client.validate_strategy_code.return_value = True
        mock_gemini_client.get_strategy_analysis.return_value = {
            'indicators': ['RSI', 'ATR'],
            'entry_conditions': ['RSI < 30'],
            'exit_conditions': ['RSI > 70'],
            'risk_management': ['1% per trade', 'ATR-based stops'],
            'timeframes': ['15m'],
            'markets': ['Cryptocurrency']
        }
        
        # ACT: Call the full pipeline - generate strategy from natural language
        response = client.post("/api/strategies/from_natural_language", json={
            "description": strategy_description
        })
        
        # ASSERT: Check successful response
        assert response.status_code == 201
        response_data = response.json()
        
        # ASSERT: Check response structure
        assert 'id' in response_data
        assert 'name' in response_data
        assert 'code' in response_data
        assert 'params' in response_data
        assert 'description' in response_data
        
        # ASSERT: Check that all required methods are present in the code
        code = response_data['code']
        assert 'def check_signal' in code
        assert 'def get_position_size' in code
        assert 'def calculate_stops_and_targets' in code
        
        # ASSERT: Check that the strategy has proper params initialization
        assert 'self.params' in code
        # Verify that required params exist
        assert 'timeframe' in code
        assert 'exchange' in code
        
        # ASSERT: Check that the strategy has proper imports
        assert 'import pandas as pd' in code
        assert 'import numpy as np' in code
        
        # ASSERT: Check that the description was preserved
        assert response_data['description'] == strategy_description
        
        # ASSERT: Strategy should be saved to storage
        mock_strategy_storage.save_strategy.assert_called_once()
