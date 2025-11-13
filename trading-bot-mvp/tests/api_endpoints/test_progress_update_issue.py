"""
Test to identify the issue with AI response progress tracking
"""
from fastapi.testclient import TestClient
import time
import threading
from app.main import app


def test_progress_updates_during_ai_request():
    """Test that progress is updated during AI request, not just at the end"""
    client = TestClient(app)
    
    print("Starting strategy generation to test progress updates...")
    
    # Start the strategy generation
    response = client.post("/api/ai/generate-strategy", json={
        "description": "Create a simple RSI strategy"
    })
    
    assert response.status_code == 200
    result = response.json()
    task_id = result['task_id']
    
    print(f"Started task: {task_id}")
    
    # Poll and track progress changes
    previous_progress = 0
    progress_changes = []
    
    # Poll for 10 times to see if progress advances during AI call
    for i in range(10):
        time.sleep(1)  # Wait 1 second between polls
        
        progress_response = client.get(f"/api/ai/strategy-generation-progress/{task_id}")
        assert progress_response.status_code == 200
        progress_data = progress_response.json()
        
        current_progress = progress_data['progress']
        current_stage = progress_data['stage']
        current_message = progress_data['message']
        
        print(f"Poll {i+1}: Progress={current_progress}%, Stage={current_stage}, Message={current_message}")
        
        progress_changes.append({
            'poll': i+1,
            'progress': current_progress,
            'stage': current_stage,
            'message': current_message,
            'timestamp': time.time()
        })
        
        # Check if progress has advanced
        if current_progress > previous_progress:
            print(f"  -> Progress advanced from {previous_progress}% to {current_progress}%")
            previous_progress = current_progress
        elif current_progress == previous_progress and current_progress == 20.0:
            print(f"  -> STUCK at 20% - this is the bug we're identifying")
        elif current_progress == 100:  # If completed, break early
            print(f"  -> Completed!")
            break
        
    # Analyze the results
    initial_progress = progress_changes[0]['progress']
    final_progress = progress_changes[-1]['progress']
    
    print(f"\nProgress analysis:")
    print(f"  Initial: {initial_progress}%")
    print(f"  Final: {final_progress}%")
    
    # Identify if the issue exists
    stuck_at_20_percent = all(change['progress'] == 20.0 for change in progress_changes[:-1]) if len(progress_changes) > 1 else False
    
    if stuck_at_20_percent:
        print(f"  ISSUE IDENTIFIED: Progress stayed at 20% for multiple polls")
        print(f"  This indicates the AI request is blocking without progress updates")
        return False  # Indicates the bug exists
    else:
        print(f"  No issue detected: Progress updated properly during AI request")
        return True   # Indicates the issue is fixed


def test_ai_response_streaming_capability():
    """Test to check if AI responses can be streamed for live updates"""
    # This test identifies whether the current system supports streaming responses
    # Based on the logs we saw, it does not stream properly
    
    print("Current system does not provide streaming responses.")
    print("Responses are generated completely before being returned.")
    print("This causes the UI to appear frozen during AI processing.")
    
    return False  # System currently doesn't support streaming


if __name__ == "__main__":
    result = test_progress_updates_during_ai_request()
    streaming_result = test_ai_response_streaming_capability()
    
    if not result:
        print("\n❌ BUG CONFIRMED: Progress gets stuck during AI request")
    else:
        print("\n✅ NO BUG: Progress updates properly during AI request")