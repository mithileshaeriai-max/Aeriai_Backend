"""
Pydantic schemas for Question model.
Handles AI-generated question serialization.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from ..models.question import QuestionType


class QuestionBase(BaseModel):
    """Base question schema"""
    question_text: str
    question_type: QuestionType
    options: Optional[str] = None


class QuestionResponse(QuestionBase):
    """Schema for question response"""
    id: int
    prompt_id: int
    order_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class GenerateQuestionsRequest(BaseModel):
    """Request schema for question generation"""
    prompt_text: str = Field(..., min_length=10, max_length=5000)
    category: Optional[str] = Field(None, max_length=100)
    num_questions: int = Field(default=5, ge=1, le=20, 
                               description="Number of questions to generate")


class GenerateQuestionsResponse(BaseModel):
    """Response schema for question generation"""
    prompt_id: int
    questions: List[QuestionResponse]
    tokens_used: int
    processing_time: int
    remaining_quota: int