"""
Application configuration using Pydantic Settings.
Loads environment variables and provides app-wide config.
"""
import os
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://postgres:7282@localhost:5432/ai_question_db",
        description="PostgreSQL database URL"
    )
    
    # Claude AI (Anthropic) - OpenAI se change
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    # ANTHROPIC_API_KEY: str = Field(
    #     default="",
    #     description="ANTHROPIC_API_KEY"
    # )
    
    # Claude Model Configuration
    CLAUDE_MODEL: str = Field(
        default="claude-sonnet-4-20250514",  # Latest Sonnet model
        description="Claude model to use"
    )
    
    CLAUDE_MAX_TOKENS: int = Field(
        default=4096,
        description="Maximum tokens in Claude response"
    )
    
    # App Settings
    SECRET_KEY: str = Field(
        default="a9f4c8e6c9b1d1f7e2b8bfa6a7c0f9e8c2c1a3b9d4e5f6a8b7c6d9e8f4a",
        description="Secret key for security"
    )
    DEBUG: bool = Field(default=True)
    
    # Usage Limits
    FREE_TIER_DAILY_LIMIT: int = Field(default=10)
    PAID_TIER_DAILY_LIMIT: int = Field(default=1000)
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True
        extra = 'ignore'


@lru_cache()
def get_settings() -> Settings:
    """
    Cache settings to avoid reading .env multiple times.
    Returns singleton instance.
    """
    return Settings()