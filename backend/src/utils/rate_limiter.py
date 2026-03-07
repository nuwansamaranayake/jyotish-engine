from datetime import datetime, timedelta
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

class SimpleRateLimiter:
    """In-memory rate limiter for showcase endpoint."""
    
    def __init__(self):
        # Storage: {identifier: {"count": int, "reset_time": datetime}}
        self.storage: Dict[str, dict] = {}
    
    def check_limit(
        self, 
        identifier: str, 
        limit: int = 100,
        window_hours: int = 24
    ) -> tuple[bool, int]:
        """
        Check if request is within rate limit.
        
        Args:
            identifier: API key or IP address
            limit: Max requests per window
            window_hours: Time window in hours
            
        Returns:
            (allowed: bool, remaining: int)
        """
        now = datetime.utcnow()
        
        # Get or create entry
        if identifier not in self.storage:
            self.storage[identifier] = {
                "count": 0,
                "reset_time": now + timedelta(hours=window_hours)
            }
        
        entry = self.storage[identifier]
        
        # Check if window expired
        if now >= entry["reset_time"]:
            # Reset window
            entry["count"] = 0
            entry["reset_time"] = now + timedelta(hours=window_hours)
        
        # Check limit
        if entry["count"] >= limit:
            return False, 0
        
        # Increment and allow
        entry["count"] += 1
        remaining = limit - entry["count"]
        
        logger.info(f"Rate limit check: {identifier} - {entry['count']}/{limit}")
        
        return True, remaining
    
    def cleanup_expired(self):
        """Remove expired entries (call periodically)."""
        now = datetime.utcnow()
        expired = [
            k for k, v in self.storage.items() 
            if now >= v["reset_time"]
        ]
        for k in expired:
            del self.storage[k]
        
        if expired:
            logger.info(f"Cleaned up {len(expired)} expired rate limit entries")

# Global instance
rate_limiter = SimpleRateLimiter()
