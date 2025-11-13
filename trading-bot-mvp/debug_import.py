# Test script to identify the hanging issue
import sys
import os
print("Python executable:", sys.executable)
print("Python version:", sys.version)

# Try importing the app module
try:
    from app.main import app
    print("Successfully imported app.main")
except Exception as e:
    print(f"Error importing app.main: {e}")
    import traceback
    traceback.print_exc()

# Try creating a test client
try:
    from fastapi.testclient import TestClient
    client = TestClient(app)
    print("Successfully created TestClient")
except Exception as e:
    print(f"Error creating TestClient: {e}")
    import traceback
    traceback.print_exc()