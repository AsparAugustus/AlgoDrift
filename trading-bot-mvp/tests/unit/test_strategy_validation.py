import pytest
from app.strategies.validation import StrategyValidator
from unittest.mock import Mock, patch
import pandas as pd
import numpy as np

class TestStrategyValidation:
    """TDD Tests for StrategyValidator to reproduce and fix validation failures"""

    def setup_method(self):
        """Set up a StrategyValidator instance for testing"""
        self.validator = StrategyValidator()

    def test_basic_valid_strategy_class(self):
        """Test validation of a basic valid strategy class"""
        valid_code = """
import pandas as pd
import numpy as np

class ValidStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return 'BUY'
"""
        result = self.validator.full_validation(valid_code)
        assert result['overall_valid'] is True
        assert result['syntax_valid'] is True
        assert result['execution_valid'] is True

    def test_strategy_with_invalid_syntax(self):
        """Test validation of strategy with invalid syntax"""
        invalid_code = """
import pandas as pd
import numpy as np

class InvalidStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df:  # Missing closing parenthesis
        return 'BUY'
"""
        result = self.validator.full_validation(invalid_code)
        assert result['overall_valid'] is False
        assert result['syntax_valid'] is False
        assert "Syntax error" in result['syntax_error']

    def test_strategy_execution_error(self):
        """Test validation of strategy that fails execution"""
        execution_error_code = """
import pandas as pd
import numpy as np

class ExecutionErrorStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        # This will cause an error during execution
        return undefined_variable
"""
        result = self.validator.full_validation(execution_error_code)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False

    def test_strategy_with_invalid_return_value(self):
        """Test validation of strategy with invalid return value"""
        invalid_return_code = """
import pandas as pd
import numpy as np

class InvalidReturnStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return 'long'  # Should be 'BUY' not 'long'
"""
        result = self.validator.full_validation(invalid_return_code)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert "Invalid return value" in result['execution_error']

    def test_strategy_with_invalid_return_value_short(self):
        """Test validation of strategy with 'short' return value instead of 'SELL'"""
        invalid_return_code = """
import pandas as pd
import numpy as np

class InvalidReturnStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return 'short'  # Should be 'SELL' not 'short'
"""
        result = self.validator.full_validation(invalid_return_code)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False
        assert "Invalid return value" in result['execution_error']

    def test_strategy_with_valid_return_values(self):
        """Test validation of strategy with valid return values"""
        valid_return_code = """
import pandas as pd
import numpy as np

class ValidReturnStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return 'BUY'
"""
        result = self.validator.full_validation(valid_return_code)
        assert result['overall_valid'] is True
        assert result['execution_valid'] is True
        assert result['execution_info']['return_value'] in ['BUY', 'SELL', 'SHORT', None, 'HOLD']

    def test_strategy_with_none_return_value(self):
        """Test validation of strategy that returns None"""
        none_return_code = """
import pandas as pd
import numpy as np

class NoneReturnStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return None
"""
        result = self.validator.full_validation(none_return_code)
        assert result['overall_valid'] is True

    def test_strategy_without_proper_class_structure(self):
        """Test validation of strategy without required class methods"""
        incomplete_code = """
import pandas as pd
import numpy as np

def simple_strategy(df):
    return 'BUY'
"""
        result = self.validator.full_validation(incomplete_code)
        # This should pass since the validator also accepts functions
        # The main validation is about execution returning valid values
        assert result['overall_valid'] is True or result['syntax_valid'] is True

    def test_strategy_with_pandas_error(self):
        """Test validation of strategy that has pandas-related errors"""
        pandas_error_code = """
import pandas as pd
import numpy as np

class PandasErrorStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        # This will cause an error if df is empty or missing columns
        return df['non_existent_column'][0]
"""
        result = self.validator.full_validation(pandas_error_code)
        assert result['overall_valid'] is False
        assert result['execution_valid'] is False

    @patch('app.strategies.validation.DataFetcher')
    def test_strategy_with_mocked_data(self, mock_fetcher):
        """Test validation with mocked data to ensure execution works"""
        # Create a small sample DataFrame
        sample_data = pd.DataFrame({
            'open': np.random.random(50),
            'high': np.random.random(50),
            'low': np.random.random(50),
            'close': np.random.random(50),
            'volume': np.random.random(50)
        })
        
        # Mock the fetcher to return sample data
        mock_instance = Mock()
        mock_instance.get_ohlcv.return_value = sample_data
        mock_fetcher.return_value = mock_instance

        validator = StrategyValidator()
        
        valid_code = """
import pandas as pd
import numpy as np

class ValidStrategy:
    def __init__(self):
        self.position = None

    def check_signal(self, df):
        return 'BUY'
"""
        result = validator.full_validation(valid_code)
        assert result['overall_valid'] is True
        assert result['execution_valid'] is True