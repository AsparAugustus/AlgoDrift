import pytest
from app.strategies.validation import validate_strategy_code
from app.strategies.storage import StrategyStorage
from unittest.mock import Mock
import tempfile
import os

class TestValidationLogging:
    """Test validation with enhanced logging to debug failures"""

    def test_validation_failure_debugging(self):
        """Test to reproduce validation failure and examine what's happening"""
        # Test case 1: Strategy that should fail validation
        failing_strategy = '''
import pandas as pd
import numpy as np

def bad_strategy():  # Missing df parameter - this should fail
    return 'BUY'
'''
        
        print("Testing strategy that should fail validation...")
        result = validate_strategy_code(failing_strategy)
        print(f"Result: {result}")
        
        # Test case 2: Another failing case
        failing_strategy2 = '''
# Missing imports - this might cause issues
def strategy_func(df):
    return 'long'  # Should be 'BUY', not 'long'
'''
        
        print("\nTesting strategy with invalid return value...")
        result2 = validate_strategy_code(failing_strategy2)
        print(f"Result: {result2}")
        
        # Test case 3: Valid strategy
        working_strategy = '''
import pandas as pd
import numpy as np

def valid_strategy(df):
    return 'BUY'
'''
        
        print("\nTesting strategy that should work...")
        result3 = validate_strategy_code(working_strategy)
        print(f"Result: {result3}")
        
        # Test case 4: AI-generated-like strategy that might be problematic
        ai_like_strategy = '''
import pandas as pd
import numpy as np

class StrategyGen:
    def __init__(self):
        self.params = {}
    
    def check_signal(self, df):
        import talib  # This might not be available
        return 'BUY'
'''
        
        print("\nTesting strategy with potential import issues...")
        result4 = validate_strategy_code(ai_like_strategy)
        print(f"Result: {result4}")

    def test_storage_validation_with_debugging(self):
        """Test the storage validation with detailed debugging"""
        temp_db_fd, temp_db_path = tempfile.mkstemp(suffix='.db')
        db_url = f"sqlite:///{temp_db_path}"
        
        try:
            from app.database import Database
            db = Database(db_url)
            db.init()
            storage = StrategyStorage(db=db)
            
            # Test with a failing strategy
            failing_code = '''
def bad_func():  # No df parameter
    return 'BUY'
'''
            
            print(f"Testing storage validation for failing code...")
            
            # This should fail validation and provide detailed info
            try:
                strategy_id = storage.save_strategy(
                    name="Debug Strategy",
                    code=failing_code,
                    params={},
                    description="For debugging",
                    validate=True
                )
                print("Storage validation unexpectedly succeeded")
            except ValueError as e:
                print(f"Storage validation failed as expected: {e}")
            
            # Test with valid code
            valid_code = '''
import pandas as pd

def good_func(df):
    return 'BUY'
'''
            
            print(f"Testing storage validation for valid code...")
            strategy_id = storage.save_strategy(
                name="Valid Strategy",
                code=valid_code,
                params={},
                description="Valid strategy",
                validate=True
            )
            print(f"Valid strategy saved successfully with ID: {strategy_id}")
            
        finally:
            os.close(temp_db_fd)
            os.unlink(temp_db_path)

if __name__ == "__main__":
    test = TestValidationLogging()
    test.test_validation_failure_debugging()
    test.test_storage_validation_with_debugging()