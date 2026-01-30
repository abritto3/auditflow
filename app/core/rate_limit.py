import time

import redis
from fastapi import HTTPException

from app.core.config import settings

r = redis.from_url(settings.redis_url, decode_responses=True)


def check_rate_limit(key: str, limit_per_minute: int) -> None:
    now = int(time.time())
    window = now // 60
    redis_key = f"rl:{key}:{window}"

    count = r.incr(redis_key)
    if count == 1:
        r.expire(redis_key, 70)

    if count > limit_per_minute:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
