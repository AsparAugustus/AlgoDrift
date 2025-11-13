import pytest
from unittest.mock import Mock, patch
from app.strategies.validation import StrategyValidator
from app.strategies.manual_validator import StrategyValidatorService
import pandas as pd
import numpy as np
import ast
import inspect


class TestStrategyValidationEngine:
    """Comprehensive tests for the strategy validation engine"""

    def setup_method(self):
        """Set up test fixtures"""
        self.validator = StrategyValidator()
        self.manual_validator = StrategyValidatorService()

    def test_syntax_validation_with_proper_structure(self):
        """Test validation of syntactically correct strategy structures"""
        valid_code = """
import pandas as pd
import numpy as np

class ValidStrategy:
    def __init__(self):
        self.params = {'atr_period': 14}

    def check_signal(self, df):
        return 'BUY'

    def get_position_size(self, balance, atr, entry_price=None):
        return balance * 0.01

    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        stop_loss = entry_price - (atr * 2.0) if is_long else entry_price + (atr * 2.0)
        take_profit = entry_price + (atr * 3.0) if is_long else entry_price - (atr * 3.0)
        return stop_loss, take_profit
"""
        
        result = self.validator.full_validation(valid_code)
        assert result['overall_valid'] is True
        assert result['syntax_valid'] is True

    def test_syntax_validation_detects_syntax_errors(self):
        """Test validation detects syntax errors"""
        invalid_code = """
import pandas as pd
import numpy as np

class InvalidStrategy:
    def __init__(self):
        self.params = {'atr_period': 14}
    
    def check_signal(self, df:  # Missing closing parenthesis
        return 'BUY'
"""
        
        result = self.validator.full_validation(invalid_code)
        assert result['overall_valid'] is False
        assert result['syntax_valid'] is False
        assert 'Syntax error' in result['syntax_error']

    def test_execution_validation_with_valid_data(self):
        """Test execution validation with valid data"""
        # Create sample OHLCV data
        sample_data = pd.DataFrame({
            'open': [100, 101, 102, 103, 104],
            'high': [105, 106, 107, 108, 109],
            'low': [99, 100, 101, 102, 103],
            'close': [104, 105, 106, 107, 108],
            'volume': [1000, 1100, 1200, 1300, 1400]
        })

        valid_code = """
import pandas as pd
import numpy as np

class ValidStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        return 'BUY'
"""
        
        result = self.validator.full_validation(valid_code)
        assert result['overall_valid'] is True
        assert result['execution_valid'] is True

    def test_execution_validation_with_invalid_return_values(self):
        """Test that execution validation catches invalid return values"""
        # Test with 'long' instead of 'BUY'
        code_with_long = """
import pandas as pd
import numpy as np

class InvalidReturnStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        return 'long'
"""
        
        result = self.validator.full_validation(code_with_long)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert 'Invalid return value' in result['execution_error']
        
        # Test with 'short' instead of 'SELL'
        code_with_short = """
import pandas as pd
import numpy as np

class InvalidReturnStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        return 'short'
"""
        
        result = self.validator.full_validation(code_with_short)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert 'Invalid return value' in result['execution_error']

    def test_validation_detects_missing_methods(self):
        """Test validation detects strategies missing required methods"""
        incomplete_code = """
import pandas as pd
import numpy as np

class IncompleteStrategy:
    def __init__(self):
        self.params = {}

    # Missing check_signal method
"""
        
        # This should fail syntax validation because there's no check_signal method
        # but the validator should find it during execution validation
        result = self.validator.full_validation(incomplete_code)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False

    def test_validation_with_function_based_strategy(self):
        """Test validation works with function-based strategies, not just class-based"""
        function_based_code = """
import pandas as pd
import numpy as np

def simple_strategy(df):
    return 'BUY'
"""
        
        result = self.validator.full_validation(function_based_code)
        # Function-based strategies should be accepted too
        assert result['overall_valid'] is True

    def test_manual_validation_detects_common_issues(self):
        """Test manual validation service detects common strategy issues"""
        problematic_code = """
import pandas as pd
import numpy as np

class ProblematicStrategy:
    def __init__(self):
        # Missing params initialization
        pass

    def check_signal(self, df):
        # Only buy signals, no sell signals
        return 'BUY'

    def get_position_size(self, balance, atr, entry_price=None):
        return balance * 0.1  # Risking 10% per trade, which is high

    # Missing calculate_stops_and_targets method
"""
        
        manual_result = self.manual_validator.validate_strategy_manually(problematic_code)
        
        # Should detect multiple issues
        assert len(manual_result['issues']) > 0
        assert manual_result['is_valid'] is False
        
        # Check for specific issues
        issues_text = ' '.join(manual_result['issues']).lower()
        assert 'missing params attribute' in issues_text or 'params' in issues_text
        assert 'missing calculate_stops_and_targets method' in issues_text
        # The missing sell signals detection might not be in all implementations

    def test_manual_validation_fixes_common_issues(self):
        """Test that manual validation can fix common strategy issues"""
        problematic_code = """
import pandas as np

class ProblematicStrategy:
    def __init__(self):
        pass

    def check_signal(self, df):
        return 'long'
"""
        
        # Apply fixes
        fixed_code = self.manual_validator.fix_common_issues(problematic_code)
        
        # Check that issues were fixed
        assert 'import pandas as pd' in fixed_code
        assert 'import numpy as np' in fixed_code
        assert "'long'" not in fixed_code  # Should be replaced with 'BUY'
        assert "'BUY'" in fixed_code

    def test_validation_for_rsi_strategy_specific_cases(self):
        """Test validation specifically for RSI strategies which might have common issues"""
        rsi_strategy_code = """
import pandas as pd
import numpy as np

class RSIStrategy:
    def __init__(self):
        self.params = {
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70
        }

    def check_signal(self, df):
        # Calculate RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.params['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.params['rsi_period']).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        if current_rsi < self.params['rsi_oversold']:
            return 'BUY'
        elif current_rsi > self.params['rsi_overbought']:
            return 'SELL'  # Proper exit condition
        else:
            return None

    def get_position_size(self, balance, atr, entry_price=None):
        return balance * 0.02

    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        stop_distance = atr * 2.0
        tp_distance = atr * 3.0
        
        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
        
        return stop_loss, take_profit
"""
        
        basic_result = self.validator.full_validation(rsi_strategy_code)
        assert basic_result['overall_valid'] is True
        
        manual_result = self.manual_validator.validate_strategy_manually(rsi_strategy_code)
        assert manual_result['is_valid'] is True
        assert len(manual_result['issues']) == 0

    def test_validation_with_edge_cases(self):
        """Test validation with edge cases that might cause failures"""
        # Code with pandas errors
        pandas_error_code = """
import pandas as pd
import numpy as np

class PandasErrorStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        # This will cause an error if df is empty or missing columns
        if len(df) == 0:
            return None
        return 'BUY'
"""
        
        result = self.validator.full_validation(pandas_error_code)
        # This should pass because the condition handles empty df
        assert result['overall_valid'] is True

        # Code with no return statement in check_signal
        no_return_code = """
import pandas as pd
import numpy as np

class NoReturnStrategy:
    def __init__(self):
        self.params = {}

    def check_signal(self, df):
        # No return statement - implicitly returns None
        x = 1 + 1
"""
        
        result = self.validator.full_validation(no_return_code)
        # This should be valid since None is an acceptable return value
        assert result['overall_valid'] is True

    def test_validation_of_strategy_with_proper_exit_conditions(self):
        """Test validation properly recognizes strategies with proper exit conditions"""
        good_exit_code = """
import pandas as pd
import numpy as np

class GoodExitStrategy:
    def __init__(self):
        self.params = {
            'sma_period': 20,
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70
        }

    def check_signal(self, df):
        # Calculate indicators
        sma = df['close'].rolling(window=self.params['sma_period']).mean()
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.params['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.params['rsi_period']).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        current_price = df['close'].iloc[-1]
        current_sma = sma.iloc[-1]
        current_rsi = rsi.iloc[-1]
        
        # Entry and exit conditions
        if current_rsi < self.params['rsi_oversold'] and current_price > current_sma:
            return 'BUY'  # Enter long when oversold and above trend
        elif current_rsi > self.params['rsi_overbought'] or current_price < current_sma:
            return 'SELL'  # Exit long when overbought or below trend
        else:
            return None

    def get_position_size(self, balance, atr, entry_price=None):
        return balance * 0.01

    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        stop_distance = atr * 2.0
        tp_distance = atr * 3.0
        
        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
        
        return stop_loss, take_profit
"""
        
        basic_result = self.validator.full_validation(good_exit_code)
        assert basic_result['overall_valid'] is True
        
        manual_result = self.manual_validator.validate_strategy_manually(good_exit_code)
        assert manual_result['is_valid'] is True
        # Manual validation might detect fewer issues for a properly structured strategy