"""
Debug script to check the backtest API endpoint with proper request body
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test the correct API endpoint with proper request body
print("Testing correct API endpoint with proper request body:")

request_data = {
    "strategy_id": "test-strategy",
    "symbol": "BTC/USDT",
    "start_date": "2023-01-01T00:00:00",
    "end_date": "2023-01-02T00:00:00",
    "initial_capital": 10000
}

try:
    response = client.post("/api/backtest", json=request_data)
    print(f"POST /api/backtest: {response.status_code}")
    print(f"Response: {response.text[:200]}...")  # First 200 chars
except Exception as e:
    print(f"POST /api/backtest: Error - {e}")

# Also check if the API endpoint is properly mounted by checking OpenAPI schema
print("\nChecking OpenAPI schema for backtest endpoint...")
try:
    schema_response = client.get("/openapi.json")
    if schema_response.status_code == 200:
        schema = schema_response.json()
        paths = schema.get("paths", {})
        print(f"Available paths with 'backtest': {[path for path in paths.keys() if 'backtest' in path]}")
except Exception as e:
    print(f"Could not fetch schema: {e}")