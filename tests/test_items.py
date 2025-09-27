"""
Test item management endpoints.

This module tests:
- Item CRUD operations
- Item search and filtering
- Item ownership management
"""

import pytest
from fastapi import status


class TestItems:
    """Test item management functionality."""

    def test_create_item(self, client, auth_headers):
        """Test creating a new item."""
        item_data = {
            "title": "Test Item",
            "description": "This is a test item",
        }
        
        response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == item_data["title"]
        assert data["description"] == item_data["description"]
        assert data["is_active"] is True
        assert "owner_id" in data
        assert "id" in data

    def test_create_item_invalid_data(self, client, auth_headers):
        """Test creating item with invalid data."""
        item_data = {
            "title": "",  # Empty title
            "description": "x" * 1001,  # Too long description
        }
        
        response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_items(self, client, auth_headers):
        """Test getting list of items."""
        response = client.get("/api/v1/items/", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    def test_get_items_pagination(self, client, auth_headers):
        """Test item pagination."""
        response = client.get("/api/v1/items/?skip=0&limit=1", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 1

    def test_get_items_search(self, client, auth_headers):
        """Test item search functionality."""
        # First create an item
        item_data = {"title": "Searchable Item", "description": "This item can be searched"}
        client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        
        # Then search for it
        response = client.get("/api/v1/items/?search=Searchable", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    def test_get_items_filter_by_active(self, client, auth_headers):
        """Test filtering items by active status."""
        response = client.get("/api/v1/items/?is_active=true", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        # All returned items should be active
        for item in data:
            assert item["is_active"] is True

    def test_get_item_by_id(self, client, auth_headers):
        """Test getting item by ID."""
        # First create an item
        item_data = {"title": "Test Item", "description": "Test description"}
        create_response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        item_id = create_response.json()["id"]
        
        # Then get it by ID
        response = client.get(f"/api/v1/items/{item_id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == item_id
        assert data["title"] == item_data["title"]

    def test_get_nonexistent_item(self, client, auth_headers):
        """Test getting nonexistent item."""
        response = client.get("/api/v1/items/99999", headers=auth_headers)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Item not found" in response.json()["detail"]

    def test_update_item(self, client, auth_headers):
        """Test updating an item."""
        # First create an item
        item_data = {"title": "Original Title", "description": "Original description"}
        create_response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        item_id = create_response.json()["id"]
        
        # Then update it
        update_data = {
            "title": "Updated Title",
            "description": "Updated description",
        }
        
        response = client.put(
            f"/api/v1/items/{item_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]

    def test_update_item_partial(self, client, auth_headers):
        """Test partial update of an item."""
        # First create an item
        item_data = {"title": "Original Title", "description": "Original description"}
        create_response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        item_id = create_response.json()["id"]
        
        # Then partially update it
        update_data = {"title": "Updated Title Only"}
        
        response = client.put(
            f"/api/v1/items/{item_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == item_data["description"]  # Should remain unchanged

    def test_update_item_unauthorized(self, client, auth_headers, db_session):
        """Test updating another user's item (should fail for non-superuser)."""
        # Create another user and item
        from app.models.user import User
        from app.models.item import Item
        from app.core.security import get_password_hash
        
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=get_password_hash("password123"),
        )
        db_session.add(other_user)
        db_session.commit()
        
        other_item = Item(
            title="Other User's Item",
            description="This belongs to another user",
            owner_id=other_user.id,
        )
        db_session.add(other_item)
        db_session.commit()
        
        # Try to update it
        update_data = {"title": "Hacked Title"}
        
        response = client.put(
            f"/api/v1/items/{other_item.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "Not enough permissions" in response.json()["detail"]

    def test_update_item_as_superuser(self, client, superuser_auth_headers, test_user, db_session):
        """Test superuser updating another user's item."""
        # Create an item for test_user
        from app.models.item import Item
        
        item = Item(
            title="Test User's Item",
            description="This belongs to test user",
            owner_id=test_user.id,
        )
        db_session.add(item)
        db_session.commit()
        
        # Update it as superuser
        update_data = {"title": "Superuser Updated Title"}
        
        response = client.put(
            f"/api/v1/items/{item.id}",
            json=update_data,
            headers=superuser_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]

    def test_delete_item(self, client, auth_headers):
        """Test deleting an item."""
        # First create an item
        item_data = {"title": "Item to Delete", "description": "This will be deleted"}
        create_response = client.post("/api/v1/items/", json=item_data, headers=auth_headers)
        item_id = create_response.json()["id"]
        
        # Then delete it
        response = client.delete(f"/api/v1/items/{item_id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"]

    def test_delete_item_unauthorized(self, client, auth_headers, db_session):
        """Test deleting another user's item (should fail for non-superuser)."""
        # Create another user and item
        from app.models.user import User
        from app.models.item import Item
        from app.core.security import get_password_hash
        
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=get_password_hash("password123"),
        )
        db_session.add(other_user)
        db_session.commit()
        
        other_item = Item(
            title="Other User's Item",
            description="This belongs to another user",
            owner_id=other_user.id,
        )
        db_session.add(other_item)
        db_session.commit()
        
        # Try to delete it
        response = client.delete(f"/api/v1/items/{other_item.id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "Not enough permissions" in response.json()["detail"]

    def test_get_user_items(self, client, auth_headers, test_user):
        """Test getting items owned by a specific user."""
        response = client.get(f"/api/v1/items/user/{test_user.id}/items", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    def test_get_user_items_nonexistent_user(self, client, auth_headers):
        """Test getting items for nonexistent user."""
        response = client.get("/api/v1/items/user/99999/items", headers=auth_headers)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "User not found" in response.json()["detail"]