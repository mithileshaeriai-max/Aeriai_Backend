"""
Usage tracking and limit enforcement service.
Manages user quotas based on subscription tier.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from ..models.user import User, UserTier
from ..models.prompt import Prompt
from ..config import get_settings

settings = get_settings()


class UsageService:
    """
    Manages user usage limits and quotas.
    Enforces tier-based restrictions.
    """
    
    @staticmethod
    def get_daily_limit(tier: UserTier) -> int:
        """
        Get daily generation limit for user tier.
        
        Args:
            tier: User's subscription tier
            
        Returns:
            Daily limit count
        """
        if tier == UserTier.PAID:
            return settings.PAID_TIER_DAILY_LIMIT
        return settings.FREE_TIER_DAILY_LIMIT
    
    @staticmethod
    def get_usage_today(db: Session, user_id: int) -> int:
        """
        Count user's generations today.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Number of generations today
        """
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        count = db.query(func.count(Prompt.id)).filter(
            Prompt.user_id == user_id,
            Prompt.created_at >= today_start
        ).scalar()
        
        return count or 0
    
    @staticmethod
    def check_quota(db: Session, user: User) -> tuple[bool, int]:
        """
        Check if user has remaining quota.
        
        Args:
            db: Database session
            user: User instance
            
        Returns:
            Tuple of (has_quota, remaining_count)
        """
        usage_today = UsageService.get_usage_today(db, user.id)
        daily_limit = UsageService.get_daily_limit(user.tier)
        remaining = daily_limit - usage_today
        
        return remaining > 0, max(0, remaining)
    
    @staticmethod
    def get_quota_reset_time() -> datetime:
        """
        Get timestamp when quota resets (midnight UTC).
        
        Returns:
            Datetime of next reset
        """
        now = datetime.utcnow()
        tomorrow = now + timedelta(days=1)
        reset_time = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
        return reset_time