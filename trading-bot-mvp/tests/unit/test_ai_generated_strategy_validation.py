import pytest
from app.strategies.validation import StrategyValidator
from app.ai.gemini_client import GeminiClient
from unittest.mock import Mock, patch
import pandas as pd
import numpy as np

class TestAIGeneratedStrategyValidation:
    """Tests for validating AI-generated strategies"""

    def setup_method(self):
        """Set up test fixtures"""
        self.validator = StrategyValidator()

    def test_ai_generated_strategy_with_class_approach(self):
        """Test validation of a typical AI-generated strategy class"""
        ai_generated_code = """
import pandas as pd
import numpy as np

class TrendFollowingStrategy:
    def __init__(self):
        self.params = {
            'sma_period': 20,
            'atr_period': 14,
            'atr_multiplier': 2.0
        }

    def check_signal(self, df):
        # Calculate indicators
        df['sma'] = df['close'].rolling(window=self.params['sma_period']).mean()
        df['atr'] = self.calculate_atr(df, self.params['atr_period'])
        
        # Get the latest values
        current_price = df['close'].iloc[-1]
        sma_value = df['sma'].iloc[-1]
        
        # Simple signal logic: buy when price is above SMA
        if current_price > sma_value:
            return 'BUY'
        elif current_price < sma_value:
            return 'SELL'
        else:
            return None

    def calculate_atr(self, df, period):
        # Calculate True Range and ATR
        df['h-l'] = df['high'] - df['low']
        df['h-pc'] = abs(df['high'] - df['close'].shift())
        df['l-pc'] = abs(df['low'] - df['close'].shift())
        df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
        df['atr'] = df['tr'].rolling(window=period).mean()
        return df['atr']
"""
        result = self.validator.full_validation(ai_generated_code)
        assert result['overall_valid'] is True, f"Validation failed: {result}"
        assert result['syntax_valid'] is True
        assert result['execution_valid'] is True

    def test_ai_generated_strategy_with_function_approach(self):
        """Test validation of a typical AI-generated strategy function"""
        ai_generated_code = """
import pandas as pd
import numpy as np

def mean_reversion_strategy(df):
    # Calculate moving average and standard deviation
    sma = df['close'].rolling(window=20).mean()
    std = df['close'].rolling(window=20).std()
    
    current_price = df['close'].iloc[-1]
    current_sma = sma.iloc[-1]
    current_std = std.iloc[-1]
    
    # Buy if price is more than 1 std below mean
    if current_price < current_sma - current_std:
        return 'BUY'
    # Sell if price is more than 1 std above mean
    elif current_price > current_sma + current_std:
        return 'SELL'
    # Otherwise hold
    else:
        return None
"""
        result = self.validator.full_validation(ai_generated_code)
        assert result['overall_valid'] is True, f"Validation failed: {result}"
        assert result['syntax_valid'] is True
        assert result['execution_valid'] is True

    def test_ai_generated_strategy_with_long_return_values(self):
        """Test that strategies with 'long'/'short' return values are properly detected as invalid"""
        ai_generated_code = """
import pandas as pd
import numpy as np

class IncorrectReturnStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        # This should return 'BUY' and 'SELL' instead of 'long' and 'short'
        return 'long'
"""
        result = self.validator.full_validation(ai_generated_code)
        # This should fail execution validation because of the return value check
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert "Invalid return value" in result['execution_error']

    def test_ai_generated_strategy_with_short_return_values(self):
        """Test that strategies with 'short' return values are properly detected as invalid"""
        ai_generated_code = """
import pandas as pd
import numpy as np

class IncorrectReturnStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        # This should return 'SELL' instead of 'short'
        return 'short'
"""
        result = self.validator.full_validation(ai_generated_code)
        # This should fail execution validation because of the return value check
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert "Invalid return value" in result['execution_error']

    @patch('app.strategies.validation.DataFetcher')
    def test_validation_with_mocked_data(self, mock_fetcher):
        """Test validation with controlled data to check the execution logic"""
        # Create sample OHLCV data
        sample_data = pd.DataFrame({
            'open': [100, 101, 102, 103, 104],
            'high': [105, 106, 107, 108, 109],
            'low': [99, 100, 101, 102, 103],
            'close': [104, 105, 106, 107, 108],
            'volume': [1000, 1100, 1200, 1300, 1400]
        })

        # Mock the data fetcher
        mock_instance = Mock()
        mock_instance.get_ohlcv.return_value = sample_data
        mock_fetcher.return_value = mock_instance

        # Create a validator with mocked data fetcher
        validator = StrategyValidator()

        code = """
import pandas as pd
import numpy as np

class TestStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        return 'BUY'
"""
        result = validator.full_validation(code)
        assert result['overall_valid'] is True
        assert result['execution_valid'] is True
        assert result['execution_info']['return_value'] == 'BUY'