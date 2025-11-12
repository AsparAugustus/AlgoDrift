"""
Test the progress tracking functionality end-to-end
"""
import asyncio
import aiohttp
import time
import threading
import json

def run_test():
    async def test_progress_tracking():
        print("Testing progress tracking functionality...")
        
        base_url = "http://127.0.0.1:8000"  # Local server
        
        try:
            async with aiohttp.ClientSession() as session:
                print("\n1. Initiating strategy generation...")
                
                # Test the new endpoint for initiating strategy generation
                payload = {
                    "description": "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
                }
                
                async with session.post(f"{base_url}/api/ai/generate-strategy", json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        print(f"✅ Generation initiated successfully: {result}")
                        
                        task_id = result.get('task_id')
                        if not task_id:
                            print("❌ No task_id returned")
                            return False
                            
                        print(f"2. Monitoring progress for task: {task_id}")
                        
                        # Poll for progress updates
                        start_time = time.time()
                        max_time = 60  # Maximum wait time in seconds
                        
                        while time.time() - start_time < max_time:
                            async with session.get(f"{base_url}/api/ai/strategy-generation-progress/{task_id}") as progress_response:
                                if progress_response.status == 200:
                                    progress_data = await progress_response.json()
                                    status = progress_data['status']
                                    progress = progress_data['progress']
                                    stage = progress_data['stage']
                                    message = progress_data['message']
                                    
                                    print(f"   Progress: {progress}% | {stage} | {message}")
                                    
                                    if status == 'completed':
                                        print("✅ Strategy generation completed successfully!")
                                        print(f"   Generated strategy: {progress_data.get('result', {}).get('name', 'Unknown')}")
                                        return True
                                    elif status == 'failed':
                                        print(f"❌ Generation failed: {progress_data.get('error', 'Unknown error')}")
                                        return False
                                else:
                                    print(f"❌ Error getting progress: {progress_response.status}")
                                    return False
                            
                            # Wait a bit before next check
                            await asyncio.sleep(1)
                        
                        print("⏰ Timeout waiting for completion")
                        return False
                    else:
                        print(f"❌ Failed to initiate generation. Status: {response.status}")
                        error_text = await response.text()
                        print(f"   Error: {error_text}")
                        return False
        except Exception as e:
            print(f"❌ Error during test: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # Run the async test
    return asyncio.run(test_progress_tracking())


def test_progress_tracking():
    print("Starting progress tracking test...")
    success = run_test()
    
    if success:
        print("\n🎉 SUCCESS: Progress tracking is working correctly!")
        print("   The web interface will now show real-time progress updates.")
        return True
    else:
        print("\n❌ FAILURE: Progress tracking is not working correctly!")
        print("   The implementation needs further work.")
        return False


if __name__ == "__main__":
    test_progress_tracking()