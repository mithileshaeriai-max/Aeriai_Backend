"""
Research schemas
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class ExtractedContext(BaseModel):
    product: str
    industry: str
    market: str
    research_goal: str


class ResearchQuestion(BaseModel):
    id: Optional[int] = None
    dimension: str
    question: str
    priority: str = "medium"
    question_type: str = "open_ended"
    reasoning: Optional[str] = None
    order_index: int = 0
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ResearchQuestionRequest(BaseModel):
    user_input: str = Field(..., min_length=10, max_length=5000)
    conversation_id: Optional[int] = None


class ResearchQuestionResponse(BaseModel):
    conversation_id: int
    extracted_context: ExtractedContext
    questions: List[ResearchQuestion]
    follow_up_strategy: List[str]
    tokens_used: int
    processing_time: int
    conversation_stage: str


class UserAnswerInput(BaseModel):
    question_id: int
    dimension: str
    answer: str


class ResearchResponseRequest(BaseModel):
    conversation_id: int
    responses: List[UserAnswerInput]


class ResearchResponseSubmission(BaseModel):
    status: str
    conversation_id: int
    answers_saved: int