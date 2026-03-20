import json
import logging
import functools
from typing import Callable

logger = logging.getLogger(__name__)

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        try:
            import redis
            from app.config import settings
            _redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
            _redis_client.ping()
            logger.info("Redis connected")
        except Exception as e:
            logger.warning(f"Redis unavailable, caching disabled: {e}")
            _redis_client = None
    return _redis_client


def cached(ttl: int = 300, key_prefix: str = ""):
    """Cache decorator for service functions. Falls back gracefully if Redis is down."""
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            r = get_redis()
            if r is None:
                return func(*args, **kwargs)

            # Build cache key from prefix + args (skip db session)
            key_parts = [key_prefix or func.__name__]
            for a in args[1:]:  # skip first arg (db session)
                key_parts.append(str(a))
            for k, v in sorted(kwargs.items()):
                if k != "db":
                    key_parts.append(f"{k}={v}")
            cache_key = ":".join(key_parts)

            try:
                hit = r.get(cache_key)
                if hit:
                    return json.loads(hit)
            except Exception:
                pass

            result = func(*args, **kwargs)

            try:
                r.setex(cache_key, ttl, json.dumps(result, default=str))
            except Exception:
                pass

            return result
        return wrapper
    return decorator


def invalidate(pattern: str):
    """Delete all cache keys matching pattern."""
    r = get_redis()
    if r is None:
        return
    try:
        keys = r.keys(pattern)
        if keys:
            r.delete(*keys)
    except Exception:
        pass
