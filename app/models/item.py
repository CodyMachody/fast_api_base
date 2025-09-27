"""
Item model for a simple CRUD example.

This module provides:
- Item database model
- Item Pydantic schemas
- Item CRUD operations
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field

from app.core.database import Base


class Item(Base):
    """
    Item database model.
    
    Represents an item in the system with basic CRUD operations.
    """
    __tablename__ = "items"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationship
    owner = relationship("User", back_populates="items")


# Update User model to include relationship
from app.models.user import User
User.items = relationship("Item", back_populates="owner")


# Pydantic schemas for API serialization
class ItemBase(BaseModel):
    """Base item schema with common fields."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)


class ItemCreate(ItemBase):
    """Schema for creating a new item."""
    pass


class ItemUpdate(BaseModel):
    """Schema for updating item information."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    is_active: Optional[bool] = None


class ItemInDB(ItemBase):
    """Schema for item data in database (includes internal fields)."""
    id: int
    is_active: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Item(ItemInDB):
    """Schema for item response (public fields only)."""
    pass


class ItemWithOwner(Item):
    """Schema for item response including owner information."""
    owner: Optional[dict] = None