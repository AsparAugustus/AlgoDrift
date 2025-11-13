"""
Test to capture and debug AI responses at each step
"""
import time
from fastapi.testclient import TestClient
from app.main import app
import json


def test_capture_ai_responses():
    """Test that captures and shows actual AI responses and progress steps"""
    client = TestClient(app)
    
    print("Testing strategy generation with response capture...")
    
    # Start the strategy generation
    response = client.post("/api/ai/generate-strategy", json={
        "description": "Create a simple RSI strategy that returns BUY"
    })
    
    print(f"Generation initiation response: {response.status_code}")
    print(f"Response JSON: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    result = response.json()
    task_id = result['task_id']
    
    print(f"Generated task ID: {task_id}")
    
    # Poll for progress and capture each response
    max_polls = 15  # Limit polls to avoid infinite loops
    for i in range(max_polls):
        progress_response = client.get(f"/api/ai/strategy-generation-progress/{task_id}")
        
        print(f"\nPoll #{i+1}: Progress response: {progress_response.status_code}")
        progress_data = progress_response.json()
        print(f"Progress JSON: {json.dumps(progress_data, indent=2)}")
        
        # Check for completion
        if progress_data.get('status') in ['completed', 'failed']:
            print(f"Process {progress_data['status']}!")
            if progress_data['status'] == 'completed':
                print(f"Generated result: {json.dumps(progress_data.get('result', {}), indent=2)}")
            elif progress_data['status'] == 'failed':
                print(f"Error: {progress_data.get('error', 'Unknown error')}")
            break
        
        # Wait before next poll
        time.sleep(2)
    else:
        print("Reached maximum polls without completion")
    
    print("Test completed")


if __name__ == "__main__":
    test_capture_ai_responses()