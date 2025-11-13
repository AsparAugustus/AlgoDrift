import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
from app.main import app
from app.ai.strategy_generator import StrategyGenerator

client = TestClient(app)

class TestAIAPI:
    """Tests for AI API endpoints with TDD approach"""
    
    @patch.object(StrategyGenerator, 'generate_strategy_with_progress')
    def test_generate_strategy_endpoint_success(self, mock_generate):
        """Test the generate-strategy endpoint returns correct response on success"""
        # Mock the strategy generator to return a specific result
        mock_result = {
            'name': 'TestStrategy',
            'description': 'Buy when price drops 10%',
            'code': 'class StrategyGen:\n    pass',
            'params': {'param1': 'value1'},
            'analysis': {'indicators': ['RSI']}
        }
        mock_generate.return_value = mock_result
        
        # Test request
        response = client.post("/api/ai/generate-strategy", 
                              json={"description": "Buy when price drops 10%"})
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["message"] == "Strategy generation initiated"
    
    @patch.object(StrategyGenerator, 'generate_strategy_with_progress')
    def test_generate_strategy_endpoint_error(self, mock_generate):
        """Test the generate-strategy endpoint returns error on failure"""
        # Mock the strategy generator to raise an exception
        mock_generate.side_effect = ValueError("Failed to generate strategy")
        
        # Test request
        response = client.post("/api/ai/generate-strategy", 
                              json={"description": "Buy when price drops 10%"})
        
        # Assertions
        assert response.status_code == 500
        assert "Failed to initiate strategy generation: Failed to generate strategy" in response.json()['detail']
    
    def test_generate_strategy_endpoint_invalid_input(self):
        """Test the generate-strategy endpoint with invalid input"""
        # Test request with missing description
        response = client.post("/api/ai/generate-strategy", 
                              json={})
        
        # Should return validation error (422)
        assert response.status_code == 422