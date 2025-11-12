import tempfile
import os
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

def test_save_strategy_from_natural_language():
    """Test that strategies are actually saved when created from natural language"""
    with patch('app.ai.strategy_generator.StrategyGenerator') as mock_generator_class:
        # Mock the strategy generator to return a specific result
        from unittest.mock import MagicMock
        mock_generator_instance = MagicMock()
        mock_generator_instance.generate_strategy.return_value = {
            'name': 'TestGeneratedStrategy',
            'description': 'Buy when price drops 10%, sell when it recovers 5%',
            'code': 'class StrategyGen:\n    def __init__(self):\n        pass\n    def check_signal(self, df):\n        return "BUY"',
            'params': {'param1': 'value1'},
            'analysis': {'indicators': ['RSI']}
        }
        mock_generator_class.return_value = mock_generator_instance

        # First, create a strategy from natural language
        response = client.post("/api/strategies/from_natural_language", 
                              json={
                                  "description": "Buy when price drops 10%, sell when it recovers 5%"
                              })
        
        assert response.status_code == 201
        data = response.json()
        assert data['name'] == 'TestGeneratedStrategy'
        assert 'id' in data  # Should have received an ID from the database
        
        # Store the ID for later use
        strategy_id = data['id']
        
        # Now, verify that the strategy was saved by retrieving it
        get_response = client.get(f"/api/strategies/{strategy_id}")
        assert get_response.status_code == 200
        retrieved_strategy = get_response.json()
        
        assert retrieved_strategy['id'] == strategy_id
        assert retrieved_strategy['name'] == 'TestGeneratedStrategy'
        assert retrieved_strategy['description'] == 'Buy when price drops 10%, sell when it recovers 5%'

def test_save_strategy_directly():
    """Test that strategies are saved when created directly"""
    strategy_data = {
        "name": "DirectSaveTest",
        "description": "Test strategy saved directly",
        "code": "class DirectSaveStrategy:\n    def check_signal(self, df):\n        return 'BUY'",
        "params": {"test_param": "test_value"}
    }
    
    # Create a strategy directly
    response = client.post("/api/strategies/", json=strategy_data)
    assert response.status_code == 201
    data = response.json()
    assert data['name'] == 'DirectSaveTest'
    assert 'id' in data
    
    strategy_id = data['id']
    
    # Verify it was saved by retrieving it
    get_response = client.get(f"/api/strategies/{strategy_id}")
    assert get_response.status_code == 200
    retrieved_strategy = get_response.json()
    
    assert retrieved_strategy['id'] == strategy_id
    assert retrieved_strategy['name'] == 'DirectSaveTest'
    assert retrieved_strategy['description'] == 'Test strategy saved directly'