"""
Redis caching layer for Calculation Engine.

Implements caching strategy for planetary calculations and chart data.
"""
import json
import hashlib
from typing import Any, Optional, Callable, TypeVar
from datetime import datetime, timedelta
from functools import wraps

import redis.asyncio as redis
from src.utils.logger import logger

T = TypeVar('T')


class CacheConfig:
    """Cache TTL configuration."""
    
    # Calculation Engine TTLs (in seconds)
    PLANETARY_POSITIONS = 24 * 60 * 60  # 24 hours
    DIVISIONAL_CHARTS = 24 * 60 * 60    # 24 hours
    COMPREHENSIVE_CHART = 24 * 60 * 60  # 24 hours
    DASHA_CALCULATIONS = 7 * 24 * 60 * 60  # 7 days (don't change often)
    PANCHANGA = 6 * 60 * 60             # 6 hours (daily data)
    TRANSIT_DATA = 1 * 60 * 60          # 1 hour (more dynamic)
    
    # Default TTL
    DEFAULT = 1 * 60 * 60  # 1 hour


class RedisCache:
    """Async Redis cache wrapper."""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """
        Initialize Redis cache.
        
        Args:
            redis_url: Redis connection URL
        """
        self.redis_url = redis_url
        self.client: Optional[redis.Redis] = None
        self._connected = False
    
    async def connect(self):
        """Establish Redis connection."""
        try:
            self.client = redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
                max_connections=50
            )
            # Test connection
            await self.client.ping()
            self._connected = True
            logger.info(f"✅ Redis cache connected: {self.redis_url}")
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            self._connected = False
            # Don't raise - allow app to run without cache
    
    async def disconnect(self):
        """Close Redis connection."""
        if self.client:
            await self.client.close()
            self._connected = False
            logger.info("Redis cache disconnected")
    
    def _generate_key(self, prefix: str, **kwargs) -> str:
        """
        Generate cache key from prefix and parameters.
        
        Args:
            prefix: Key prefix (e.g., 'chart', 'planets')
            **kwargs: Key parameters
            
        Returns:
            Cache key string
        """
        # Sort kwargs for consistent key generation
        sorted_params = sorted(kwargs.items())
        param_str = json.dumps(sorted_params, sort_keys=True)
        param_hash = hashlib.md5(param_str.encode()).hexdigest()[:12]
        
        return f"cosmic:{prefix}:{param_hash}"
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self._connected or not self.client:
            return None
        
        try:
            value = await self.client.get(key)
            if value:
                logger.debug(f"Cache HIT: {key}")
                return json.loads(value)
            logger.debug(f"Cache MISS: {key}")
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = CacheConfig.DEFAULT
    ) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
            
        Returns:
            True if successful
        """
        if not self._connected or not self.client:
            return False
        
        try:
            serialized = json.dumps(value)
            await self.client.setex(key, ttl, serialized)
            logger.debug(f"Cache SET: {key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete key from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful
        """
        if not self._connected or not self.client:
            return False
        
        try:
            await self.client.delete(key)
            logger.debug(f"Cache DELETE: {key}")
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Key pattern (e.g., 'cosmic:chart:*')
            
        Returns:
            Number of keys deleted
        """
        if not self._connected or not self.client:
            return 0
        
        try:
            cursor = 0
            deleted = 0
            
            while True:
                cursor, keys = await self.client.scan(
                    cursor=cursor,
                    match=pattern,
                    count=100
                )
                
                if keys:
                    deleted += await self.client.delete(*keys)
                
                if cursor == 0:
                    break
            
            logger.info(f"Cache DELETE pattern: {pattern} ({deleted} keys)")
            return deleted
        except Exception as e:
            logger.error(f"Cache delete pattern error: {e}")
            return 0
    
    async def get_stats(self) -> dict:
        """
        Get cache statistics.
        
        Returns:
            Cache statistics dictionary
        """
        if not self._connected or not self.client:
            return {"connected": False}
        
        try:
            info = await self.client.info('stats')
            
            return {
                "connected": True,
                "total_commands": info.get('total_commands_processed', 0),
                "keyspace_hits": info.get('keyspace_hits', 0),
                "keyspace_misses": info.get('keyspace_misses', 0),
                "hit_rate": (
                    info.get('keyspace_hits', 0) / 
                    max(1, info.get('keyspace_hits', 0) + info.get('keyspace_misses', 0))
                ) * 100,
                "used_memory_human": info.get('used_memory_human', 'N/A'),
            }
        except Exception as e:
            logger.error(f"Cache stats error: {e}")
            return {"connected": True, "error": str(e)}


# Global cache instance
cache = RedisCache()


def cached(
    prefix: str,
    ttl: int = CacheConfig.DEFAULT,
    key_builder: Optional[Callable] = None
):
    """
    Decorator for caching function results.
    
    Args:
        prefix: Cache key prefix
        ttl: Time to live in seconds
        key_builder: Optional custom key builder function
        
    Usage:
        @cached('chart', ttl=CacheConfig.COMPREHENSIVE_CHART)
        async def generate_chart(birth_datetime, latitude, longitude):
            # ... expensive calculation
            return chart_data
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key
            if key_builder:
                cache_key = key_builder(*args, **kwargs)
            else:
                # Default: use function args/kwargs
                cache_key = cache._generate_key(
                    prefix,
                    func=func.__name__,
                    args=args,
                    kwargs=kwargs
                )
            
            # Try to get from cache
            cached_value = await cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Compute value
            result = await func(*args, **kwargs)
            
            # Store in cache
            await cache.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator


# Specific cache helpers for common operations

async def cache_chart(
    chart_id: str,
    chart_data: dict,
    ttl: int = CacheConfig.COMPREHENSIVE_CHART
) -> bool:
    """Cache complete chart data."""
    key = f"cosmic:chart:{chart_id}"
    return await cache.set(key, chart_data, ttl)


async def get_cached_chart(chart_id: str) -> Optional[dict]:
    """Get cached chart data."""
    key = f"cosmic:chart:{chart_id}"
    return await cache.get(key)


async def invalidate_chart(chart_id: str) -> bool:
    """Invalidate chart cache."""
    key = f"cosmic:chart:{chart_id}"
    return await cache.delete(key)


async def cache_planetary_positions(
    birth_datetime: str,
    positions: dict,
    ttl: int = CacheConfig.PLANETARY_POSITIONS
) -> bool:
    """Cache planetary positions."""
    key = cache._generate_key('planets', datetime=birth_datetime)
    return await cache.set(key, positions, ttl)


async def get_cached_planetary_positions(
    birth_datetime: str
) -> Optional[dict]:
    """Get cached planetary positions."""
    key = cache._generate_key('planets', datetime=birth_datetime)
    return await cache.get(key)


async def cache_dasha_periods(
    chart_id: str,
    dasha_type: str,
    periods: dict,
    ttl: int = CacheConfig.DASHA_CALCULATIONS
) -> bool:
    """Cache dasha periods."""
    key = f"cosmic:dasha:{chart_id}:{dasha_type}"
    return await cache.set(key, periods, ttl)


async def get_cached_dasha_periods(
    chart_id: str,
    dasha_type: str
) -> Optional[dict]:
    """Get cached dasha periods."""
    key = f"cosmic:dasha:{chart_id}:{dasha_type}"
    return await cache.get(key)


# Cache warming strategies

async def warm_cache_for_date_range(
    start_date: datetime,
    end_date: datetime,
    interval_hours: int = 1
):
    """
    Pre-calculate and cache planetary positions for date range.
    
    Useful for transit analysis where we know future queries.
    
    Args:
        start_date: Start date
        end_date: End date
        interval_hours: Hours between calculations
    """
    logger.info(f"Warming cache: {start_date} to {end_date}")
    
    current = start_date
    cached_count = 0
    
    while current <= end_date:
        # Import here to avoid circular dependency
        from src.core.planets import calculate_planetary_positions
        
        try:
            positions = await calculate_planetary_positions(
                current.isoformat()
            )
            
            await cache_planetary_positions(
                current.isoformat(),
                positions
            )
            
            cached_count += 1
        except Exception as e:
            logger.error(f"Cache warming error for {current}: {e}")
        
        current += timedelta(hours=interval_hours)
    
    logger.info(f"Cache warming complete: {cached_count} entries")


# Monitoring and maintenance

async def get_cache_metrics() -> dict:
    """
    Get comprehensive cache metrics.
    
    Returns:
        Cache metrics dictionary
    """
    stats = await cache.get_stats()
    
    if not stats.get('connected'):
        return {
            "status": "disconnected",
            "message": "Redis cache not available"
        }
    
    # Count keys by prefix
    key_counts = {}
    for prefix in ['chart', 'planets', 'dasha', 'transit', 'panchanga']:
        pattern = f"cosmic:{prefix}:*"
        cursor = 0
        count = 0
        
        try:
            while True:
                cursor, keys = await cache.client.scan(
                    cursor=cursor,
                    match=pattern,
                    count=100
                )
                count += len(keys)
                
                if cursor == 0:
                    break
            
            key_counts[prefix] = count
        except:
            key_counts[prefix] = 0
    
    return {
        "status": "connected",
        "statistics": stats,
        "key_counts": key_counts,
        "recommendations": _get_cache_recommendations(stats)
    }


def _get_cache_recommendations(stats: dict) -> list:
    """Generate cache optimization recommendations."""
    recommendations = []
    
    hit_rate = stats.get('hit_rate', 0)
    
    if hit_rate < 50:
        recommendations.append({
            "level": "warning",
            "message": f"Low cache hit rate: {hit_rate:.1f}%. Consider increasing TTLs or reviewing cache keys."
        })
    elif hit_rate > 90:
        recommendations.append({
            "level": "success",
            "message": f"Excellent cache hit rate: {hit_rate:.1f}%"
        })
    
    return recommendations
