"""
Pydantic schemas for Prompt model.
Handles request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class PromptBase(BaseModel):
    """Base prompt schema"""
    prompt_text: str = Field(..., min_length=10, max_length=5000, 
                             description="User's prompt for question generation")
    category: Optional[str] = Field(None, max_length=100)


class PromptCreate(PromptBase):
    """Schema for creating prompt"""
    pass


class PromptResponse(PromptBase):
    """Schema for prompt response"""
    id: int
    user_id: int
    tokens_used: int
    processing_time: int
    created_at: datetime
    
    class Config:
        from_attributes = True