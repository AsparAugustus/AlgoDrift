"""
Debug script to check both backtest API endpoints
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test both possible API endpoints with proper request body
request_data = {
    "strategy_id": "test-strategy",
    "symbol": "BTC/USDT",
    "start_date": "2023-01-01T00:00:00",
    "end_date": "2023-01-02T00:00:00",
    "initial_capital": 10000
}

print("Testing API endpoints with proper request body:")

endpoints_to_test = [
    "/api/backtest",
    "/api/backtest/",
]

for endpoint in endpoints_to_test:
    try:
        response = client.post(endpoint, json=request_data)
        print(f"POST {endpoint}: {response.status_code}")
        if response.status_code != 200:
            print(f"  Response: {response.text[:200]}...")
        else:
            print(f"  Success: Response length {len(response.text)}")
    except Exception as e:
        print(f"POST {endpoint}: Error - {e}")

print("\nTesting GET endpoints to see what's available:")
for endpoint in endpoints_to_test:
    try:
        response = client.get(endpoint)
        print(f"GET {endpoint}: {response.status_code}")
    except Exception as e:
        print(f"GET {endpoint}: Error - {e}")

# Also try the GET endpoint for a result
try:
    response = client.get("/api/backtest/test-result-id")
    print(f"GET /api/backtest/{{result_id}}: {response.status_code}")
except Exception as e:
    print(f"GET /api/backtest/{{result_id}}: Error - {e}")