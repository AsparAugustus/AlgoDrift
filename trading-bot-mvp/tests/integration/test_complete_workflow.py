import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestCompleteWorkflow:
    """Integration tests for complete application workflow"""

    def test_dashboard_loads_successfully(self):
        """Dashboard should load with status 200"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    def test_strategies_page_loads_successfully(self):
        """Strategies page should load with status 200"""
        response = client.get("/strategies")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    def test_backtest_page_loads_successfully(self):
        """Backtest page should load with status 200"""
        response = client.get("/backtest")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    def test_api_health_endpoint(self):
        """API health endpoint should return OK"""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_api_strategies_endpoint(self):
        """API strategies endpoint should return a list"""
        response = client.get("/api/strategies")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_api_data_endpoint(self):
        """API data endpoint should handle errors gracefully"""
        # This test will return 400 due to invalid API keys, which is expected
        response = client.post("/api/data/ohlcv", 
                              json={"symbol": "BTC/USDT", "timeframe": "15m", "limit": 10})
        # Should return 400 due to invalid API credentials
        assert response.status_code == 400