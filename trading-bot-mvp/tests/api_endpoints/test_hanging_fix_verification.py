"""
Test to confirm that the async fixes prevent indefinite hanging
"""
import time
from fastapi.testclient import TestClient
from app.main import app


def test_endpoint_no_longer_hangs_indefinitely():
    """Test that the endpoint no longer hangs indefinitely"""
    client = TestClient(app)
    
    print("Testing that endpoint no longer hangs indefinitely...")
    start_time = time.time()
    
    try:
        response = client.post("/api/strategies/from_natural_language", json={
            "description": "Create a simple strategy that returns BUY",
            "name": "SimpleTestStrategy"
        })
        
        elapsed = time.time() - start_time
        print(f"Request completed in {elapsed:.2f} seconds")
        print(f"Status code: {response.status_code}")
        
        # Check that the response came back in reasonable time (not hung indefinetely)
        # The time depends on how long the AI takes to respond, but it shouldn't hang forever
        assert elapsed < 60, f"Endpoint appears to have hung indefinitely! Took {elapsed:.2f}s"
        
        print("✅ SUCCESS: Endpoint did not hang indefinitely")
        return True
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"Exception after {elapsed:.2f}s: {e}")
        # Even if there's an exception, it should happen in finite time
        assert elapsed < 60, f"Endpoint hung before exception - took {elapsed:.2f}s: {e}"
        print("✅ SUCCESS: Endpoint responded with exception in finite time")
        return True


if __name__ == "__main__":
    success = test_endpoint_no_longer_hangs_indefinitely()
    if success:
        print("All tests passed - hanging fix verified!")
    else:
        print("Tests failed - hanging issue persists")