from app.repositories.fsm.user_membership import UserMembershipCacheRepo
from app.schemas.membership import UserMembershipCacheDomain


class _ChannelMembershioService:
    
    def __init__(self):
        self._cache_repo = UserMembershipCacheRepo()
        
    async def get_membership(self, user_id: int) -> UserMembershipCacheDomain:
        return await self._cache_repo.get(identifier=user_id)
    
    async def user_joined(self, user_id: int) -> None:
        
        membership = await self.get_membership(user_id=user_id)
        if not membership or membership.is_joined is False:
            self._cache_repo.set(identifier=user_id, obj=UserMembershipCacheDomain(is_joined=True))
    
    async def user_remove_membership(self, user_id: int) -> None:
        membership = await self.get_membership(user_id=user_id)
        if membership:
            await self._cache_repo.delete(identifier=user_id)

    async def clear_all(self) -> None:
        await self._cache_repo.clear_all()

channel_membership_service = _ChannelMembershioService()
