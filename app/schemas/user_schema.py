"""
Pydantic schemas for User model.
Handles validation and serialization.
"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from ..models.user import UserTier


class UserBase(BaseModel):
    """Base user schema with common fields"""
    email: EmailStr
    name: str


class UserCreate(UserBase):
    """Schema for creating new user"""
    pass


class UserUpdate(BaseModel):
    """Schema for updating user"""
    name: Optional[str] = None
    tier: Optional[UserTier] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response"""
    id: int
    tier: UserTier
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True