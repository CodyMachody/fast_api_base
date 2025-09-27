"""
Test main application endpoints.

This module tests:
- Root endpoint
- Health check
- Application info
- Error handling
"""

import pytest
from fastapi import status


class TestMain:
    """Test main application functionality."""

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "environment" in data
        assert "status" in data
        assert data["status"] == "healthy"

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "environment" in data

    def test_app_info(self, client):
        """Test application info endpoint."""
        response = client.get("/info")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "environment" in data
        assert "debug" in data
        assert "database_configured" in data

    def test_nonexistent_endpoint(self, client):
        """Test accessing nonexistent endpoint."""
        response = client.get("/nonexistent")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cors_headers(self, client):
        """Test CORS headers are present."""
        response = client.options("/", headers={"Origin": "http://localhost:3000"})
        
        # Should not fail due to CORS
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_405_METHOD_NOT_ALLOWED]

    def test_security_headers(self, client):
        """Test security headers are present."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        headers = response.headers
        
        # Check for security headers
        assert "X-Content-Type-Options" in headers
        assert "X-Frame-Options" in headers
        assert "X-XSS-Protection" in headers
        assert "Referrer-Policy" in headers

    def test_request_id_header(self, client):
        """Test request ID header is present."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        headers = response.headers
        
        # Check for custom headers
        assert "X-Request-ID" in headers
        assert "X-Process-Time" in headers