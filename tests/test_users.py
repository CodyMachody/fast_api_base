"""
Test user management endpoints.

This module tests:
- User CRUD operations
- User search and filtering
- User permissions
"""

import pytest
from fastapi import status


class TestUsers:
    """Test user management functionality."""

    def test_get_users(self, client, auth_headers, test_user):
        """Test getting list of users."""
        response = client.get("/api/v1/users/", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_users_pagination(self, client, auth_headers):
        """Test user pagination."""
        response = client.get("/api/v1/users/?skip=0&limit=1", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 1

    def test_get_users_search(self, client, auth_headers, test_user):
        """Test user search functionality."""
        response = client.get(
            f"/api/v1/users/?search={test_user.username}",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        if data:
            assert test_user.username in data[0]["username"]

    def test_get_user_by_id(self, client, auth_headers, test_user):
        """Test getting user by ID."""
        response = client.get(f"/api/v1/users/{test_user.id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_user.id
        assert data["username"] == test_user.username
        assert data["email"] == test_user.email

    def test_get_nonexistent_user(self, client, auth_headers):
        """Test getting nonexistent user."""
        response = client.get("/api/v1/users/99999", headers=auth_headers)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "User not found" in response.json()["detail"]

    def test_update_user_own_profile(self, client, auth_headers, test_user):
        """Test updating own user profile."""
        update_data = {
            "full_name": "Updated Name",
            "bio": "Updated bio",
        }
        
        response = client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["bio"] == update_data["bio"]

    def test_update_user_email(self, client, auth_headers, test_user):
        """Test updating user email."""
        update_data = {"email": "newemail@example.com"}
        
        response = client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == update_data["email"]

    def test_update_user_duplicate_email(self, client, auth_headers, test_user, db_session):
        """Test updating user with duplicate email."""
        # Create another user
        from app.models.user import User
        from app.core.security import get_password_hash
        
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=get_password_hash("password123"),
        )
        db_session.add(other_user)
        db_session.commit()
        
        # Try to update test_user with other_user's email
        update_data = {"email": other_user.email}
        
        response = client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already exists" in response.json()["detail"]

    def test_update_user_unauthorized(self, client, auth_headers, db_session):
        """Test updating another user's profile (should fail for non-superuser)."""
        # Create another user
        from app.models.user import User
        from app.core.security import get_password_hash
        
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=get_password_hash("password123"),
        )
        db_session.add(other_user)
        db_session.commit()
        
        update_data = {"full_name": "Hacked Name"}
        
        response = client.put(
            f"/api/v1/users/{other_user.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "Not enough permissions" in response.json()["detail"]

    def test_update_user_as_superuser(self, client, superuser_auth_headers, test_user):
        """Test superuser updating another user's profile."""
        update_data = {"full_name": "Superuser Updated Name"}
        
        response = client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=superuser_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["full_name"] == update_data["full_name"]

    def test_delete_user_own_account(self, client, auth_headers, test_user):
        """Test deleting own account."""
        response = client.delete(f"/api/v1/users/{test_user.id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]

    def test_delete_user_unauthorized(self, client, auth_headers, db_session):
        """Test deleting another user's account (should fail for non-superuser)."""
        # Create another user
        from app.models.user import User
        from app.core.security import get_password_hash
        
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=get_password_hash("password123"),
        )
        db_session.add(other_user)
        db_session.commit()
        
        response = client.delete(
            f"/api/v1/users/{other_user.id}",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "Not enough permissions" in response.json()["detail"]

    def test_delete_user_as_superuser(self, client, superuser_auth_headers, test_user):
        """Test superuser deleting another user's account."""
        response = client.delete(
            f"/api/v1/users/{test_user.id}",
            headers=superuser_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]

    def test_update_user_invalid_data(self, client, auth_headers, test_user):
        """Test updating user with invalid data."""
        update_data = {
            "email": "invalid-email",
            "username": "ab",  # Too short
        }
        
        response = client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY