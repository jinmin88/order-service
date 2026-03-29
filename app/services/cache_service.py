from __future__ import annotations

import json
from typing import Optional

import redis.asyncio as redis


# BUG #6: cache key prefix mismatch between get and set
async def get_product_cache(redis_client: redis.Redis, product_id: int) -> Optional[dict]:
    if redis_client is None:
        return None
    try:
        data = await redis_client.get(f"prod:{product_id}")  # BUG: should be "product:{product_id}"
        if data:
            return json.loads(data)
    except Exception:
        pass
    return None


async def set_product_cache(
    redis_client: redis.Redis, product_id: int, product_data: dict, ttl: int = 3600
):
    if redis_client is None:
        return
    try:
        serializable = json.loads(json.dumps(product_data, default=str))
        await redis_client.set(
            f"product:{product_id}",  # BUG: key prefix doesn't match get_product_cache
            json.dumps(serializable),
            ex=ttl,
        )
    except Exception:
        pass


async def invalidate_product_cache(redis_client: redis.Redis, product_id: int):
    if redis_client is None:
        return
    try:
        await redis_client.delete(f"product:{product_id}")
    except Exception:
        pass
