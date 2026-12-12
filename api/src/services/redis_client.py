import os
from typing import Annotated

from fastapi import Depends
from redis.asyncio import ConnectionPool, Redis


REDIS_URL = os.getenv("REDIS_URL")

redis_pool = ConnectionPool.from_url(REDIS_URL, decode_responses=True)


def get_redis_client() -> Redis:
    return Redis(connection_pool=redis_pool)

RedisDependency = Annotated[Redis, Depends(get_redis_client)]
