"""
Quick test to make sure our new API endpoints work
"""
import asyncio
import aiohttp
import time

async def test_api_endpoints():
    base_url = "http://localhost:8000"
    
    print("Testing new AI strategy generation endpoints...")
    
    # Test 1: Try to initiate strategy generation
    print("\n1. Testing /api/ai/generate-strategy endpoint...")
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "description": "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
            }
            
            async with session.post(f"{base_url}/api/ai/generate-strategy", json=payload) as response:
                status = response.status
                if status == 200:
                    result = await response.json()
                    print(f"✅ Success: {result}")
                    task_id = result.get('task_id')
                    
                    if task_id:
                        print(f"\n2. Testing progress endpoint with task_id: {task_id}")
                        # Poll for progress
                        for i in range(20):  # Try for 20 seconds max
                            async with session.get(f"{base_url}/api/ai/strategy-generation-progress/{task_id}") as progress_response:
                                if progress_response.status == 200:
                                    progress = await progress_response.json()
                                    print(f"Progress: {progress['progress']:.1f}% - {progress['stage']}: {progress['message']}")
                                    
                                    if progress['status'] == 'completed':
                                        print("✅ Strategy generation completed!")
                                        break
                                    elif progress['status'] == 'failed':
                                        print(f"❌ Generation failed: {progress.get('error', 'Unknown error')}")
                                        break
                                else:
                                    print(f"Progress check failed with status: {progress_response.status}")
                                    break
                                
                                await asyncio.sleep(1)  # Wait 1 second between checks
                else:
                    print(f"❌ Failed with status {status}")
                    error_text = await response.text()
                    print(f"Error: {error_text}")
                    
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Note: This test requires the server to be running on http://localhost:8000")
    print("Run: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000")
    asyncio.run(test_api_endpoints())