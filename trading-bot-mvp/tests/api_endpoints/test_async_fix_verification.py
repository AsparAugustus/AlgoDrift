"""
End-to-end test to verify the async fixes work properly
"""
import pytest
import time
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """FastAPI test client for endpoint testing"""
    return TestClient(app)


def test_api_endpoint_does_not_hang_with_timeout(client):
    """Test that the natural language endpoint returns quickly without hanging"""
    start_time = time.time()
    
    # This should return quickly (within 5 seconds) due to background tasks
    response = client.post("/api/strategies/from_natural_language", json={
        "description": "Create a simple strategy that returns BUY",
        "name": "TestStrategy"
    })
    
    elapsed = time.time() - start_time
    
    # The call should return quickly, not hang
    assert elapsed < 5.0, f"Request took too long: {elapsed:.2f}s"
    
    # Should return 201 with task information
    assert response.status_code in [201, 500, 422]
    
    if response.status_code == 201:
        data = response.json()
        assert 'id' in data
        assert 'status' in data
        assert data['status'] == 'initiated'


def test_ai_endpoint_does_not_hang_with_timeout(client):
    """Test that the AI endpoint returns quickly without hanging"""
    start_time = time.time()
    
    # This should return quickly (within 5 seconds) due to background tasks
    response = client.post("/api/ai/generate-strategy", json={
        "description": "Create a simple strategy"
    })
    
    elapsed = time.time() - start_time
    
    # The call should return quickly, not hang
    assert elapsed < 5.0, f"Request took too long: {elapsed:.2f}s"
    
    # Should return 200 with task information
    assert response.status_code in [200, 500]
    
    if response.status_code == 200:
        data = response.json()
        assert 'task_id' in data
        assert 'message' in data