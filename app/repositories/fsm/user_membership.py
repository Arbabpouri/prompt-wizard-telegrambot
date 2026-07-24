from app.repositories.fsm.base import CacheBaseRepo
from app.schemas.membership import UserMembershipCacheDomain


class UserMembershipCacheRepo(CacheBaseRepo[UserMembershipCacheDomain]):
    
    def __init__(self):
        super().__init__(domain=UserMembershipCacheDomain, key_prefix='membership')
    
    async def clear_all(self) -> None:
        
        cursor = 0
        
        while True:
        
            cursor, keys = await self._redis.scan(cursor, f'{self._key_prefix}:*', count=1000)
        
            if keys:
                self._redis.unlink(*keys)

            if cursor == 0:
                break
