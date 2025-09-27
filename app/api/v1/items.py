"""
Item management endpoints.

This module provides:
- Item CRUD operations
- Item search and filtering
- Item ownership management
"""

from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.core.database import get_db
from app.core.security import get_current_user, get_current_active_user
from app.models.item import Item, ItemCreate, ItemUpdate, ItemWithOwner
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[dict])
async def get_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    search: Optional[str] = Query(None, description="Search term for title or description"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    owner_id: Optional[int] = Query(None, description="Filter by owner ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Get list of items with pagination and filtering.
    
    Args:
        skip: Number of items to skip
        limit: Maximum number of items to return
        search: Search term for filtering items
        is_active: Filter by active status
        owner_id: Filter by owner ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of items with owner information
    """
    query = db.query(Item)
    
    # Apply search filter
    if search:
        query = query.filter(
            or_(
                Item.title.ilike(f"%{search}%"),
                Item.description.ilike(f"%{search}%")
            )
        )
    
    # Apply filters
    if is_active is not None:
        query = query.filter(Item.is_active == is_active)
    
    if owner_id is not None:
        query = query.filter(Item.owner_id == owner_id)
    
    # Apply pagination
    items = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "is_active": item.is_active,
            "owner_id": item.owner_id,
            "owner": {
                "id": item.owner.id,
                "username": item.owner.username,
                "full_name": item.owner.full_name,
            } if item.owner else None,
            "created_at": item.created_at,
            "updated_at": item.updated_at,
        }
        for item in items
    ]


@router.get("/{item_id}", response_model=dict)
async def get_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Get a specific item by ID.
    
    Args:
        item_id: Item ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Item information with owner details
        
    Raises:
        HTTPException: If item not found
    """
    item = db.query(Item).filter(Item.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    return {
        "id": item.id,
        "title": item.title,
        "description": item.description,
        "is_active": item.is_active,
        "owner_id": item.owner_id,
        "owner": {
            "id": item.owner.id,
            "username": item.owner.username,
            "full_name": item.owner.full_name,
        } if item.owner else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Create a new item.
    
    Args:
        item_data: Item creation data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Created item information
    """
    # Get current user from database
    current_username = current_user["username"]
    user = db.query(User).filter(User.username == current_username).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create new item
    db_item = Item(
        title=item_data.title,
        description=item_data.description,
        owner_id=user.id,
    )
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return {
        "id": db_item.id,
        "title": db_item.title,
        "description": db_item.description,
        "is_active": db_item.is_active,
        "owner_id": db_item.owner_id,
        "owner": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
        },
        "created_at": db_item.created_at,
        "updated_at": db_item.updated_at,
    }


@router.put("/{item_id}", response_model=dict)
async def update_item(
    item_id: int,
    item_update: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Update an item.
    
    Args:
        item_id: Item ID
        item_update: Item update data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Updated item information
        
    Raises:
        HTTPException: If item not found or unauthorized
    """
    # Check if item exists
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Check if user is the owner or is superuser
    current_username = current_user["username"]
    current_user_obj = db.query(User).filter(User.username == current_username).first()
    
    if item.owner_id != current_user_obj.id and not current_user_obj.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this item"
        )
    
    # Update item fields
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    db.commit()
    db.refresh(item)
    
    return {
        "id": item.id,
        "title": item.title,
        "description": item.description,
        "is_active": item.is_active,
        "owner_id": item.owner_id,
        "owner": {
            "id": item.owner.id,
            "username": item.owner.username,
            "full_name": item.owner.full_name,
        } if item.owner else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


@router.delete("/{item_id}", response_model=dict)
async def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Delete an item (soft delete by setting is_active=False).
    
    Args:
        item_id: Item ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If item not found or unauthorized
    """
    # Check if item exists
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Check if user is the owner or is superuser
    current_username = current_user["username"]
    current_user_obj = db.query(User).filter(User.username == current_username).first()
    
    if item.owner_id != current_user_obj.id and not current_user_obj.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this item"
        )
    
    # Soft delete (set is_active=False)
    item.is_active = False
    db.commit()
    
    return {"message": "Item deleted successfully"}


@router.get("/user/{user_id}/items", response_model=List[dict])
async def get_user_items(
    user_id: int,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
) -> Any:
    """
    Get items owned by a specific user.
    
    Args:
        user_id: User ID
        skip: Number of items to skip
        limit: Maximum number of items to return
        is_active: Filter by active status
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        List of items owned by the user
    """
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    query = db.query(Item).filter(Item.owner_id == user_id)
    
    # Apply filter
    if is_active is not None:
        query = query.filter(Item.is_active == is_active)
    
    # Apply pagination
    items = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "is_active": item.is_active,
            "owner_id": item.owner_id,
            "created_at": item.created_at,
            "updated_at": item.updated_at,
        }
        for item in items
    ]