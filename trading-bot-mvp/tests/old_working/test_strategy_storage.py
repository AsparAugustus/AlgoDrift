"""
TDD Tests for AI Strategy Generation Pipeline - Strategy Storage
"""
import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add the parent directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.strategies.storage import StrategyStorage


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


class TestStrategyStorage:
    """TDD Tests for the strategy storage"""

    def test_strategy_storage_integration(self, mock_strategy_storage):
        """
        TDD Test 8: Generated strategies should be properly stored in the database
        """
        # ARRANGE: Create a generated strategy
        generated_strategy = {
            'name': 'TestStrategy',
            'description': 'Test strategy for TDD',
            'code': 'test code',
            'params': {'test_param': 'test_value'}
        }
        
        # ACT: Save the strategy using the storage system
        storage = StrategyStorage()  # Use real storage but with mocked db
        strategy_id = storage.save_strategy(
            name=generated_strategy['name'],
            code=generated_strategy['code'],
            params=generated_strategy['params'],
            description=generated_strategy['description']
        )
        
        # ASSERT: Check that save_strategy was called with correct parameters
        mock_strategy_storage.save_strategy.assert_called_once_with(
            name=generated_strategy['name'],
            code=generated_strategy['code'],
            params=generated_strategy['params'],
            description=generated_strategy['description'],
            strategy_id=None
        )
        
        # Note: In the actual implementation, strategy_id would be returned by the mock
        expected_id = mock_strategy_storage.save_strategy.return_value
        assert strategy_id == expected_id
