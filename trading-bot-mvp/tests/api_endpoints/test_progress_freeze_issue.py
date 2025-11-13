"""
Test to replicate the progress tracking freezing issue and verify fix
"""
import time
import threading
from fastapi.testclient import TestClient
from app.main import app


def test_progress_tracking_freezes_issue():
    """Test that replicates the issue where progress tracking gets stuck"""
    client = TestClient(app)
    
    print("Testing strategy generation with progress tracking...")
    
    # Start the strategy generation
    response = client.post("/api/ai/generate-strategy", json={
        "description": "Create a simple RSI strategy"
    })
    
    assert response.status_code == 200
    result = response.json()
    task_id = result['task_id']
    
    print(f"Started generation with task ID: {task_id}")
    
    # Poll for progress for a limited time to avoid infinite hanging in tests
    max_wait_time = 10  # seconds
    start_time = time.time()
    status_updates = []
    
    while time.time() - start_time < max_wait_time:
        progress_response = client.get(f"/api/ai/strategy-generation-progress/{task_id}")
        assert progress_response.status_code == 200
        
        progress_data = progress_response.json()
        status_updates.append(progress_data)
        
        print(f"Progress: {progress_data['status']}, {progress_data['progress']}%, Stage: {progress_data['stage']}")
        
        # Check if it's completed
        if progress_data['status'] == 'completed':
            print("Generation completed successfully!")
            break
            
        # Check if it failed
        if progress_data['status'] == 'failed':
            print(f"Generation failed: {progress_data.get('error', 'Unknown error')}")
            break
            
        # Small pause to avoid overwhelming the server
        time.sleep(1)
    
    # After timeout, if it's still running, it indicates the freezing issue
    final_progress = status_updates[-1] if status_updates else None
    
    if final_progress and final_progress['status'] not in ['completed', 'failed']:
        print(f"ISSUE REPLICATED: Process is still running after {max_wait_time}s")
        print(f"Last status: {final_progress}")
        # This replicates the freezing issue
        assert False, f"Progress tracking appears to be frozen. Last status: {final_progress}"
    else:
        print("Process completed within timeout")


def test_background_task_completion():
    """Test that background tasks complete properly"""
    from app.utils.progress_tracker import ProgressTracker
    import uuid
    
    # Create a unique task ID for testing
    task_id = f"test_task_{uuid.uuid4().hex[:12]}"
    
    # Create a tracker and simulate a complete lifecycle
    tracker = ProgressTracker(task_id=task_id)
    
    # Simulate starting the process
    tracker.update("Initializing", 0, "Starting strategy generation")
    
    # Simulate progress
    tracker.update("Processing", 25, "Analyzing natural language")
    tracker.update("AI Generation", 50, "Generating strategy code")  
    tracker.update("Validation", 75, "Validating generated code")
    tracker.update("Fixing", 90, "Applying fixes")
    
    # Complete the task
    tracker.complete({"name": "test_strategy", "code": "test code"})
    
    # Check the final status
    status = tracker.get_status()
    print(f"Final status: {status}")
    
    assert status['status'] == 'completed'
    assert status['result'] is not None
    print("Background task completion works correctly")


if __name__ == "__main__":
    # Test the background task completion first
    test_background_task_completion()
    print("\n" + "="*50 + "\n")
    # Then test the main issue
    test_progress_tracking_freezes_issue()