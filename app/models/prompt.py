"""
Prompt model - Updated for Market Research
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class Prompt(Base):
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, index=True)

    # FK → users table MUST exist before this
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    prompt_text = Column(Text, nullable=False)
    category = Column(String, nullable=True)

    # Market Research extracted fields
    extracted_product = Column(String, nullable=True)
    extracted_industry = Column(String, nullable=True)
    extracted_market = Column(String, nullable=True)
    research_goal = Column(String, nullable=True)

    conversation_stage = Column(String, default="initial")
    total_questions_asked = Column(Integer, default=0)
    questions_answered = Column(Integer, default=0)

    tokens_used = Column(Integer, default=0)
    processing_time = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="prompts")
    questions = relationship(
        "Question",
        back_populates="prompt",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    responses = relationship(
        "UserResponse",
        back_populates="prompt",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    def __repr__(self):
        return f"<Prompt(id={self.id}, stage={self.conversation_stage})>"
