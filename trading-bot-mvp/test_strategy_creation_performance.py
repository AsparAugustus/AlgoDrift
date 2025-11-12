"""
TDD Tests for Strategy Creation Performance
"""
import time
import pytest
import requests
import uuid
from app.ai.strategy_generator import StrategyGenerator

BASE_URL = "http://localhost:8000"

def test_direct_strategy_generation_performance():
    """Test the direct strategy generation performance without API"""
    print("Testing direct strategy generation...")
    start_time = time.time()
    
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    try:
        result = generator.generate_strategy(description, show_progress=False)
        end_time = time.time()
        duration = end_time - start_time
        print(f"✅ Direct generation completed in {duration:.2f}s")
        
        assert result is not None
        assert 'code' in result
        assert 'name' in result
        assert duration < 30  # Should complete in under 30 seconds
        print(f"Generated strategy: {result['name']}")
        
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        print(f"❌ Direct generation failed in {duration:.2f}s: {e}")
        raise

def test_api_strategy_creation_performance():
    """Test the API strategy creation performance"""
    print("Testing API strategy creation...")
    start_time = time.time()
    
    # Define a simple strategy description
    strategy_desc = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    # Try the direct strategies/from_natural_language endpoint first (if it exists)
    response = requests.post(
        f"{BASE_URL}/api/strategies/from_natural_language", 
        json={"description": strategy_desc},
        timeout=30  # 30 second timeout
    )
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Response status: {response.status_code}")
    print(f"Response time: {duration:.2f}s")
    
    if response.status_code == 200:
        print(f"✅ API creation completed in {duration:.2f}s")
        result = response.json()
        assert 'id' in result
        assert 'name' in result
        assert duration < 30  # Should complete in under 30 seconds
    elif response.status_code == 408 or duration >= 30:
        print(f"❌ API creation timed out after {duration:.2f}s")
        raise TimeoutError(f"API strategy creation timed out after {duration:.2f}s")
    else:
        print(f"❌ API creation failed with status {response.status_code}: {response.text}")
        raise Exception(f"API strategy creation failed: {response.text}")

def test_async_api_strategy_creation():
    """Test the async API strategy creation performance"""
    print("Testing async API strategy creation...")
    start_time = time.time()
    
    # Initiate strategy generation
    response = requests.post(
        f"{BASE_URL}/api/ai/generate-strategy", 
        json={"description": "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"},
        timeout=30
    )
    
    if response.status_code != 200:
        end_time = time.time()
        duration = end_time - start_time
        print(f"❌ Async API initiation failed with status {response.status_code}: {response.text}")
        raise Exception(f"Async API initiation failed: {response.status_code}")
    
    task_result = response.json()
    task_id = task_result['task_id']
    print(f"Task initiated with ID: {task_id}")
    
    # Poll for completion (with timeout)
    max_wait_time = 60  # 60 seconds max wait
    poll_interval = 2   # Poll every 2 seconds
    
    elapsed = time.time() - start_time
    while elapsed < max_wait_time:
        progress_response = requests.get(f"{BASE_URL}/api/ai/strategy-generation-progress/{task_id}")
        
        if progress_response.status_code == 200:
            progress_data = progress_response.json()
            print(f"Progress: {progress_data['progress']}% - {progress_data['stage']}: {progress_data['message']}")
            
            if progress_data['status'] == 'completed':
                end_time = time.time()
                duration = end_time - start_time
                print(f"✅ Async API completed in {duration:.2f}s")
                assert duration < 60  # Should complete in under 60 seconds
                return  # Success
            elif progress_data['status'] == 'failed':
                end_time = time.time()
                duration = end_time - start_time
                print(f"❌ Async API failed after {duration:.2f}s: {progress_data['error']}")
                raise Exception(f"Async API failed: {progress_data['error']}")
        else:
            print(f"Error getting progress: {progress_response.status_code} - {progress_response.text}")
        
        time.sleep(poll_interval)
        elapsed = time.time() - start_time
    
    # If we get here, it timed out
    end_time = time.time()
    duration = end_time - start_time
    print(f"❌ Async API timed out after {duration:.2f}s")
    raise TimeoutError(f"Async API timed out after {duration:.2f}s")

if __name__ == "__main__":
    print("Running Strategy Creation Performance Tests...")
    
    try:
        print("\n1. Testing direct strategy generation...")
        test_direct_strategy_generation_performance()
        
        print("\n2. Testing API strategy creation...")
        test_api_strategy_creation_performance()
        
        print("\n3. Testing async API strategy creation...")
        test_async_api_strategy_creation()
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        raise