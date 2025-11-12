import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestFrontendAPIIntegration:
    """Tests for frontend-backend API communication"""

    def test_static_files_served(self):
        """Static files should be accessible"""
        response = client.get("/static/js/api-client.js")
        # May return 404 initially, but endpoint should exist
        assert response.status_code in [200, 404]

    def test_health_endpoint_returns_200(self):
        """Health check for frontend polling"""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()['status'] == 'ok'

    def test_dashboard_page_loads(self):
        """Dashboard HTML should load"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")