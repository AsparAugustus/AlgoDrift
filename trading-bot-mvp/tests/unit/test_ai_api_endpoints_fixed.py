"""
Fixed TDD Tests for AI Strategy Generation Pipeline - API Endpoints
"""
import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI, APIRouter
from app.api import strategies as strategies_module
from app.api import ai as ai_module


@pytest.fixture
def client():
    """FastAPI test client"""
    # Create a minimal app for testing
    app = FastAPI()
    
    # Create API router and include only the necessary routes
    api_router = APIRouter(prefix="/api")
    api_router.include_router(strategies_module.router)
    api_router.include_router(ai_module.router)
    app.include_router(api_router)
    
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


class TestAIAPIEndpoints:
    """TDD Tests for the AI related API endpoints"""

    def test_web_api_endpoint_for_strategy_generation(self, client, mock_gemini_client, mock_strategy_storage):
        """
        TDD Test: Web API endpoint should successfully process natural language strategy requests
        """
        # ARRANGE: Mock a successful strategy generation
        generated_code = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        self.params = {}

    def check_signal(self, df: pd.DataFrame) -> str:
        return 'BUY'

    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        return min(balance * 0.01, balance / 10)

    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        stop_distance = atr * 2.0
        tp_distance = atr * 3.0

        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance

        return stop_loss, take_profit'''

        mock_gemini_client.generate_strategy_code.return_value = generated_code
        mock_gemini_client.validate_strategy_code.return_value = True
        mock_gemini_client.get_strategy_analysis.return_value = {}

        # ACT: Call the API endpoint
        response = client.post("/api/strategies/from_natural_language", json={
            "description": "A simple strategy that always buys"
        })

        # ASSERT: Check for successful response
        assert response.status_code == 201
        data = response.json()

        # ASSERT: Check that all required fields are present
        assert 'id' in data
        assert 'name' in data
        assert 'code' in data
        assert 'params' in data
        assert 'description' in data
        assert data['description'] == "A simple strategy that always buys"

    def test_web_api_handles_generation_errors_gracefully(self, client, mock_gemini_client):
        """
        TDD Test: Web API should handle strategy generation errors gracefully
        """
        # ARRANGE: Mock the Gemini client to raise an exception
        mock_gemini_client.generate_strategy_code.side_effect = Exception("Gemini API error")

        # ACT: Call the API endpoint
        response = client.post("/api/strategies/from_natural_language", json={
            "description": "A strategy that will fail to generate"
        })

        # ASSERT: Check for proper error response
        assert response.status_code == 500
        error_data = response.json()
        assert 'detail' in error_data
        assert 'Failed to generate strategy' in error_data['detail']