import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from app.strategies.storage import StrategyStorage

client = TestClient(app)

class TestStrategiesAPI:
    """Tests for strategies API following TDD approach"""
    
    def test_list_strategies_empty_database(self):
        """Test that list strategies endpoint returns empty list when no strategies exist"""
        # Mock the storage to return an empty list
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.list_strategies.return_value = []
            
            response = client.get("/api/strategies/")
            
            assert response.status_code == 200
            assert response.json() == []

    def test_list_strategies_with_data(self):
        """Test that list strategies endpoint returns strategies when they exist"""
        mock_strategies = [
            {
                'id': 'test-id-1',
                'name': 'Strategy1',
                'description': 'First strategy',
                'created_at': '2023-01-01T00:00:00',
                'status': 'active'
            },
            {
                'id': 'test-id-2', 
                'name': 'Strategy2',
                'description': 'Second strategy',
                'created_at': '2023-01-02T00:00:00',
                'status': 'active'
            }
        ]
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.list_strategies.return_value = mock_strategies
            
            response = client.get("/api/strategies/")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]['name'] == 'Strategy1'
            assert data[1]['name'] == 'Strategy2'

    def test_create_strategy_success(self):
        """Test creating a strategy via API saves it correctly"""
        strategy_data = {
            "name": "TestStrategy",
            "description": "Test strategy description",
            "code": "def test_function():\n    pass",
            "params": {"param1": "value1"}
        }
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.save_strategy.return_value = "generated-id-123"
            
            response = client.post("/api/strategies/", json=strategy_data)
            
            assert response.status_code == 201
            data = response.json()
            assert data['id'] == "generated-id-123"
            assert data['name'] == "TestStrategy"
            assert data['description'] == "Test strategy description"
            
            # Verify save_strategy was called with correct parameters
            mock_storage.save_strategy.assert_called_once_with(
                name="TestStrategy",
                code="def test_function():\n    pass",
                params={"param1": "value1"},
                description="Test strategy description"
            )

    def test_create_strategy_error_handling(self):
        """Test that create strategy handles errors properly"""
        strategy_data = {
            "name": "TestStrategy",
            "description": "Test strategy description", 
            "code": "def test_function():\n    pass",
            "params": {"param1": "value1"}
        }
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.save_strategy.side_effect = Exception("Database error")
            
            response = client.post("/api/strategies/", json=strategy_data)
            
            assert response.status_code == 500
            assert "Failed to save strategy" in response.json()['detail']

    def test_get_strategy_success(self):
        """Test retrieving a strategy via API"""
        mock_strategy = {
            'id': 'test-id-123',
            'name': 'RetrievedStrategy',
            'description': 'Retrieved strategy description',
            'code': 'def retrieved_function():\n    pass',
            'parameters': {'param1': 'value1'},
            'created_at': '2023-01-01T00:00:00',
            'status': 'active'
        }
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.load_strategy.return_value = mock_strategy
            
            response = client.get("/api/strategies/test-id-123")
            
            assert response.status_code == 200
            data = response.json()
            assert data['id'] == 'test-id-123'
            assert data['name'] == 'RetrievedStrategy'

    def test_get_strategy_not_found(self):
        """Test that getting a non-existent strategy returns 404"""
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.load_strategy.return_value = None
            
            response = client.get("/api/strategies/non-existent-id")
            
            assert response.status_code == 404
            assert response.json()['detail'] == "Strategy not found"

    def test_get_strategy_error_handling(self):
        """Test that get strategy handles errors properly"""
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.load_strategy.side_effect = Exception("Database error")
            
            response = client.get("/api/strategies/test-id-123")
            
            assert response.status_code == 500
            assert "Failed to fetch strategy" in response.json()['detail']

    def test_update_strategy_success(self):
        """Test updating a strategy via API"""
        update_data = {
            "name": "UpdatedStrategy",
            "description": "Updated description",
            "code": "def updated_function():\n    pass",
            "params": {"updated_param": "updated_value"}
        }
        
        mock_updated_strategy = {
            'id': 'test-id-123',
            'name': 'UpdatedStrategy',
            'description': 'Updated description',
            'code': 'def updated_function():\n    pass',
            'parameters': {"updated_param": "updated_value"},
            'created_at': '2023-01-01T00:00:00',
            'status': 'active'
        }
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.update_strategy.return_value = True
            mock_storage.load_strategy.return_value = mock_updated_strategy
            
            response = client.put("/api/strategies/test-id-123", json=update_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data['name'] == 'UpdatedStrategy'
            
            # Verify update_strategy was called correctly
            mock_storage.update_strategy.assert_called_once()

    def test_update_strategy_not_found(self):
        """Test that updating a non-existent strategy returns 404"""
        update_data = {
            "name": "UpdatedStrategy",
            "description": "Updated description",
            "code": "def updated_function():\n    pass",
            "params": {"updated_param": "updated_value"}
        }
        
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.update_strategy.return_value = False  # Not found
            
            response = client.put("/api/strategies/non-existent-id", json=update_data)
            
            assert response.status_code == 404
            assert response.json()['detail'] == "Strategy not found"

    def test_delete_strategy_success(self):
        """Test deleting a strategy via API"""
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.delete_strategy.return_value = True
            
            response = client.delete("/api/strategies/test-id-123")
            
            assert response.status_code == 200
            assert response.json()['message'] == "Strategy deleted successfully"
            
            # Verify delete_strategy was called
            mock_storage.delete_strategy.assert_called_once_with('test-id-123')

    def test_delete_strategy_not_found(self):
        """Test that deleting a non-existent strategy returns 404"""
        with patch('app.api.strategies.storage') as mock_storage:
            mock_storage.delete_strategy.return_value = False  # Not found
            
            response = client.delete("/api/strategies/non-existent-id")
            
            assert response.status_code == 404
            assert response.json()['detail'] == "Strategy not found"

    def test_create_strategy_from_natural_language_success(self):
        """Test creating strategy from natural language saves to database"""
        from unittest.mock import MagicMock
        
        mock_generator_instance = MagicMock()
        mock_generator_instance.generate_strategy.return_value = {
            'name': 'GeneratedStrategy',
            'description': 'Buy when price drops',
            'code': 'def strategy(): pass',
            'params': {'param1': 'value1'},
            'analysis': {'indicators': ['RSI']}
        }
        
        # Mock both StrategyGenerator and storage
        with patch('app.api.strategies.StrategyGenerator') as mock_generator_class, \
             patch('app.api.strategies.storage') as mock_storage:
            
            mock_generator_class.return_value = mock_generator_instance
            mock_storage.save_strategy.return_value = 'generated-strategy-id'
            
            response = client.post("/api/strategies/from_natural_language", 
                                  json={"description": "Buy when price drops 10%"})
            
            assert response.status_code == 201
            data = response.json()
            assert data['id'] == 'generated-strategy-id'
            assert data['name'] == 'GeneratedStrategy'
            assert data['description'] == 'Buy when price drops'
            
            # Verify the strategy was saved to the database
            mock_storage.save_strategy.assert_called_once()
            call_args = mock_storage.save_strategy.call_args
            assert call_args[1]['name'] == 'GeneratedStrategy'
            assert call_args[1]['description'] == 'Buy when price drops'

    def test_create_strategy_from_natural_language_error_handling(self):
        """Test that creating strategy from NL handles errors properly"""
        with patch('app.api.strategies.StrategyGenerator') as mock_generator_class:
            mock_instance = MagicMock()
            mock_instance.generate_strategy.side_effect = Exception("Gemini API error")
            mock_generator_class.return_value = mock_instance
            
            response = client.post("/api/strategies/from_natural_language", 
                                  json={"description": "Buy when price drops 10%"})
            
            assert response.status_code == 500
            assert "Failed to generate strategy" in response.json()['detail']

    def test_create_strategy_from_natural_language_with_custom_name(self):
        """Test creating strategy from NL with custom name"""
        from unittest.mock import MagicMock
        
        mock_generator_instance = MagicMock()
        mock_generator_instance.generate_strategy.return_value = {
            'name': 'GeneratedStrategy',  # This will be overridden by custom name
            'description': 'Buy when price drops',
            'code': 'def strategy(): pass',
            'params': {'param1': 'value1'},
            'analysis': {'indicators': ['RSI']}
        }
        
        with patch('app.api.strategies.StrategyGenerator') as mock_generator_class, \
             patch('app.api.strategies.storage') as mock_storage:
            
            mock_generator_class.return_value = mock_generator_instance
            mock_storage.save_strategy.return_value = 'generated-strategy-id'
            
            response = client.post("/api/strategies/from_natural_language", 
                                  json={
                                      "description": "Buy when price drops 10%",
                                      "name": "CustomName"
                                  })
            
            assert response.status_code == 201
            data = response.json()
            assert data['name'] == 'CustomName'  # Custom name should override generated name
            
            # Verify the custom name was used when saving
            call_args = mock_storage.save_strategy.call_args
            assert call_args[1]['name'] == 'CustomName'