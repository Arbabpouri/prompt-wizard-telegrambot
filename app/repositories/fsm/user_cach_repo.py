from app.repositories.fsm.base import CacheBaseRepo
from app.schemas.user import UserCacheDomain


class UserCacheRepo(CacheBaseRepo[UserCacheDomain]):
    
    def __init__(self):
        super().__init__(domain=UserCacheDomain)    
