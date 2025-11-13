"""
Test to reproduce the hanging issue and verify the fix
"""
import time
import pytest
from fastapi.testclient import TestClient
from app.main import app


def test_identify_where_endpoint_hangs():
    """Test to identify exactly where the endpoint hangs"""
    client = TestClient(app)
    
    print("Testing endpoint that was previously hanging...")
    start_time = time.time()
    
    try:
        response = client.post("/api/strategies/from_natural_language", json={
            "description": "Create a simple strategy that returns BUY",
            "name": "SimpleTestStrategy"
        })
        
        elapsed = time.time() - start_time
        print(f"Request completed in {elapsed:.2f} seconds")
        print(f"Status code: {response.status_code}")
        
        # If it took longer than 5 seconds, it likely hung
        if elapsed > 5:
            print(f"Endpoint still hangs! Took {elapsed:.2f}s")
            assert False, f"Endpoint still hangs after fix - took {elapsed:.2f}s"
        else:
            print("Endpoint responded quickly as expected")
            assert True
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"Exception after {elapsed:.2f}s: {e}")
        if elapsed > 5:
            print("Endpoint hung before exception")
            assert False, f"Endpoint hung before exception - took {elapsed:.2f}s: {e}"
        else:
            print("Endpoint responded quickly with exception as expected")
            # It's okay to have exceptions as long as they happen quickly
            assert True


if __name__ == "__main__":
    test_identify_where_endpoint_hangs()