"""
User Response model - Tracks answers to research questions
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class UserResponse(Base):
    """User answers to market research questions"""
    __tablename__ = "user_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    prompt_id = Column(Integer, ForeignKey("prompts.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("generated_questions.id"), nullable=False)
    
    dimension = Column(String, nullable=False)
    response_text = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    prompt = relationship("Prompt", back_populates="responses")
    question = relationship("Question", back_populates="responses")
    
    def __repr__(self):
        return f"<UserResponse(id={self.id}, dimension={self.dimension})>"