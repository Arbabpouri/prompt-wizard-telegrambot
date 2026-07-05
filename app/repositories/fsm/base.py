from typing import Optional, Type, final
from app.schemas.base import DomainBase
from app.infrastructure.cache.redis import Redis, redis_client


class CacheBaseRepo[TDomain]:
    
    _redis: Redis
    _ttl: int
    _key_prefix: str
    _domain: Type[TDomain | DomainBase]

    def __init__(self, domain: Type[TDomain] ,redis: Optional[Redis] = redis_client, ttl: Optional[int] = 3600, key_prefix: Optional[str] = "fms"):
        self._redis = redis
        self._ttl = ttl
        self._key_prefix = key_prefix
        self._domain = domain

    @final
    def _key_builder(self, identifier: str | int):
        return f"{self._key_prefix}:{identifier}"
    
    @final
    async def get(self, identifier: int | str) -> TDomain | None:
        key = self._key_builder(identifier=identifier)
        exiting_data = await self._redis.get(key)
        if not exiting_data:
            return None
        return self._domain.model_validate_json(json_data=exiting_data)
    
    @final
    async def set(self, identifier: str | int, obj: TDomain | DomainBase) -> TDomain | None:
        key = self._key_builder(identifier=identifier)
        
        await self._redis.set(
            name=key,
            value=obj.model_dump_json(exclude_none=True),
            ex=self._ttl
        )
        
        return obj
    
    @final
    async def delete(self, identifier: int | str) -> bool:
        
        key = self._key_builder(identifier=identifier)
        deleted = await self._redis.delete(key)
        return deleted > 0
