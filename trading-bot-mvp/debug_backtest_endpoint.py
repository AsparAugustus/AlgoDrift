"""
Debug script to check available backtest endpoints
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Check different possible backtest endpoint paths
paths_to_test = [
    "/api/backtest",
    "/api/backtest/",
    "/backtest",
    "/backtest/",
]

print("Testing backtest endpoint availability:")
for path in paths_to_test:
    try:
        response = client.get(path)
        print(f"GET {path}: {response.status_code}")
    except Exception as e:
        print(f"GET {path}: Error - {e}")

    try:
        response = client.post(path, json={})
        print(f"POST {path}: {response.status_code}")
    except Exception as e:
        print(f"POST {path}: Error - {e}")

    print()