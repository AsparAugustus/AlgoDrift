import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)

class TestFrontendStrategySave:
    """Tests for frontend strategy save functionality following TDD approach"""
    
    def test_frontend_api_client_create_strategy_endpoint(self):
        """Test that the API endpoint used by frontend to create strategy works"""
        strategy_data = {
            "name": "FrontendTestStrategy",
            "description": "Strategy created through frontend API client",
            "code": "def frontend_test_strategy():\n    return 'success'",
            "params": {"risk": 0.02, "position_size": 0.1}
        }
        
        response = client.post("/api/strategies/", json=strategy_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data['name'] == "FrontendTestStrategy"
        assert data['description'] == "Strategy created through frontend API client"
        assert 'id' in data
        
        # Verify it was saved by retrieving it
        get_response = client.get(f"/api/strategies/{data['id']}")
        assert get_response.status_code == 200
        retrieved = get_response.json()
        assert retrieved['name'] == "FrontendTestStrategy"

    def test_frontend_natural_language_endpoint(self):
        """Test that the NL-to-strategy endpoint (used by frontend) works and saves strategies"""
        with patch('app.api.strategies.StrategyGenerator') as mock_generator_class:
            mock_instance = MagicMock()
            mock_instance.generate_strategy.return_value = {
                'name': 'FrontendGeneratedStrategy',
                'description': 'Buy when price drops 10%',
                'code': 'def generated_strategy():\n    return "BUY"',
                'params': {'threshold': 10},
                'analysis': {'indicators': ['price']}
            }
            
            mock_generator_class.return_value = mock_instance
            
            response = client.post("/api/strategies/from_natural_language",
                                  json={"description": "Buy when price drops 10%"})
            
            assert response.status_code == 201
            data = response.json()
            assert data['name'] == 'FrontendGeneratedStrategy'
            assert 'id' in data
            
            # Verify it was saved to database
            get_response = client.get(f"/api/strategies/{data['id']}")
            assert get_response.status_code == 200

    def test_frontend_get_strategies_endpoint(self):
        """Test that the endpoint to list strategies (used by frontend) works"""
        # First, create a test strategy
        strategy_data = {
            "name": "ListTestStrategy",
            "description": "Strategy for testing list functionality",
            "code": "def list_test(): pass",
            "params": {}
        }
        
        create_response = client.post("/api/strategies/", json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        
        # Now test the list endpoint
        response = client.get("/api/strategies/")
        assert response.status_code == 200
        strategies = response.json()
        
        # Find our test strategy in the list
        found_strategy = None
        for strategy in strategies:
            if strategy['id'] == strategy_id:
                found_strategy = strategy
                break
        
        assert found_strategy is not None
        assert found_strategy['name'] == 'ListTestStrategy'

    def test_frontend_get_specific_strategy_endpoint(self):
        """Test that the endpoint to get a specific strategy works"""
        # First, create a test strategy
        strategy_data = {
            "name": "SpecificTestStrategy",
            "description": "Specific strategy for testing",
            "code": "def specific_test(): return 'test'",
            "params": {"param": "value"}
        }
        
        create_response = client.post("/api/strategies/", json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        
        # Now test the get specific strategy endpoint
        response = client.get(f"/api/strategies/{strategy_id}")
        assert response.status_code == 200
        strategy = response.json()
        
        assert strategy['id'] == strategy_id
        assert strategy['name'] == 'SpecificTestStrategy'
        assert strategy['description'] == 'Specific strategy for testing'

    def test_frontend_delete_strategy_endpoint(self):
        """Test that the delete strategy endpoint (used by frontend) works"""
        # First, create a test strategy
        strategy_data = {
            "name": "DeleteTestStrategy",
            "description": "Strategy to test deletion",
            "code": "def delete_test(): pass",
            "params": {}
        }
        
        create_response = client.post("/api/strategies/", json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        
        # Verify it exists
        get_response = client.get(f"/api/strategies/{strategy_id}")
        assert get_response.status_code == 200
        
        # Now delete it
        delete_response = client.delete(f"/api/strategies/{strategy_id}")
        assert delete_response.status_code == 200
        assert delete_response.json()['message'] == "Strategy deleted successfully"
        
        # Verify it's gone
        get_response_after = client.get(f"/api/strategies/{strategy_id}")
        assert get_response_after.status_code == 404

    def test_frontend_update_strategy_endpoint(self):
        """Test that the update strategy endpoint (used by frontend) works"""
        # First, create a test strategy
        strategy_data = {
            "name": "OriginalName",
            "description": "Original description",
            "code": "def original(): pass",
            "params": {"original": "param"}
        }
        
        create_response = client.post("/api/strategies/", json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        
        # Now update it
        update_data = {
            "name": "UpdatedName",
            "description": "Updated description",
            "code": "def updated(): return 'updated'",
            "params": {"updated": "param"}
        }
        
        put_response = client.put(f"/api/strategies/{strategy_id}", json=update_data)
        assert put_response.status_code == 200
        
        # Verify the update
        get_response = client.get(f"/api/strategies/{strategy_id}")
        assert get_response.status_code == 200
        updated_strategy = get_response.json()
        assert updated_strategy['name'] == 'UpdatedName'
        assert updated_strategy['description'] == 'Updated description'