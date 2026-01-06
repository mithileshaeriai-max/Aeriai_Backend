"""
Question model - Updated for Market Research
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base


class QuestionType(str, enum.Enum):
    """Types of questions"""
    OPEN_ENDED = "open_ended"
    MULTIPLE_CHOICE = "multiple_choice"
    RATING_SCALE = "rating_scale"
    YES_NO = "yes_no"
    NUMERIC = "numeric"


class Question(Base):
    """AI-generated question model"""
    __tablename__ = "generated_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    prompt_id = Column(Integer, ForeignKey("prompts.id"), nullable=False)
    
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), default=QuestionType.OPEN_ENDED)
    options = Column(Text, nullable=True)
    
    # Market Research fields
    dimension = Column(String, nullable=True)
    priority = Column(String, default="medium")
    reasoning = Column(Text, nullable=True)
    
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    prompt = relationship("Prompt", back_populates="questions")
    responses = relationship("UserResponse", back_populates="question", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Question(id={self.id}, dimension={self.dimension})>"