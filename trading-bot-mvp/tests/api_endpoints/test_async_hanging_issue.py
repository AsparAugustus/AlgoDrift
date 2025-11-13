"""
Test to identify async hanging issues in API endpoints
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from fastapi import FastAPI
from app.main import app


@pytest.fixture
def client():
    """FastAPI test client for endpoint testing"""
    return TestClient(app)


def test_ai_generation_endpoint_hanging_issue(client):
    """Test that demonstrates the hanging issue with AI endpoint"""
    import time
    
    # This test should reveal the hanging issue
    start_time = time.time()
    
    try:
        # This call should potentially hang if external services are not responding
        response = client.post("/api/ai/generate-strategy", json={
            "description": "Create a simple strategy that returns BUY"
        })
        
        elapsed = time.time() - start_time
        
        # If it takes longer than 5 seconds, it's likely hanging
        if elapsed > 5:
            print(f"WARNING: AI generation took {elapsed:.2f} seconds - potential hanging issue")
            assert False, f"Endpoint hung for {elapsed:.2f} seconds"
        
        # Otherwise, check the response
        assert response.status_code in [200, 500]  # 200 for success, 500 for service error
        if response.status_code == 200:
            data = response.json()
            assert 'task_id' in data
    except Exception as e:
        elapsed = time.time() - start_time
        if elapsed > 5:
            print(f"WARNING: Request timed out after {elapsed:.2f} seconds - hanging confirmed")
            raise AssertionError(f"Request hung for {elapsed:.2f} seconds: {e}")
        else:
            raise e


def test_strategy_endpoint_hanging_issue(client):
    """Test that demonstrates hanging issue with strategy creation from natural language"""
    import time
    
    start_time = time.time()
    
    try:
        response = client.post("/api/strategies/from_natural_language", json={
            "description": "Create a simple strategy that returns BUY"
        })
        
        elapsed = time.time() - start_time
        
        # If it takes longer than 5 seconds, it's likely hanging
        if elapsed > 5:
            print(f"WARNING: Strategy creation took {elapsed:.2f} seconds - potential hanging issue")
            assert False, f"Endpoint hung for {elapsed:.2f} seconds"
        
        # Check that endpoint is accessible (even if it fails for other reasons)
        assert response.status_code in [201, 500, 422]
    except Exception as e:
        elapsed = time.time() - start_time
        if elapsed > 5:
            print(f"WARNING: Request timed out after {elapsed:.2f} seconds - hanging confirmed")
            raise AssertionError(f"Request hung for {elapsed:.2f} seconds: {e}")
        else:
            raise e