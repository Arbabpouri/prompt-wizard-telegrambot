from app.repositories.fsm.base import CacheBaseRepo
from app.schemas.prompt import PromptCacheDomain


class PromptCacheRepo(CacheBaseRepo[PromptCacheDomain]):
    
    def __init__(self):
        super().__init__(domain=PromptCacheDomain, key_prefix='prompt')    
