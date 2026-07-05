from app.schemas.channel import ChannelMemberShipModelDomain
from app.repositories.db.channel_membership_repo import ChannelMemberShipSqlRepo
from app.services.base import DbServiceBase


class _ChannelMemberShipService(DbServiceBase):
    
    def __init__(self, db_repo: ChannelMemberShipSqlRepo = ChannelMemberShipSqlRepo()):
        super().__init__(db_repo=db_repo)
        self._db_repo: ChannelMemberShipSqlRepo
        
    async def get_membership(self, telegram_user_id: int, telegram_channel_id: int) -> ChannelMemberShipModelDomain | None:
        membership  = await self._db_repo.get_by_telegram_id(
            telegram_user_id=telegram_user_id, 
            telegram_channel_id=telegram_channel_id,
        )
        return membership 

    async def add_membership(self, telegram_user_id: int, telegram_channel_id: int) -> ChannelMemberShipModelDomain | None:
        existing  = await self.get_membership(
            telegram_user_id=telegram_user_id, 
            telegram_channel_id=telegram_channel_id,
        )
        if existing :
            return existing 
        
        new_membership  = ChannelMemberShipModelDomain(
            telegram_user_id=telegram_user_id,
            telegram_channel_id=telegram_channel_id,
        )
        
        created  = await self._db_repo.create(obj=new_membership)
        return created 
    
    async def remove_membership(self, telegram_user_id: int, telegram_channel_id: int) -> bool:
        existing = await self.get_membership(
            telegram_user_id=telegram_user_id, 
            telegram_channel_id=telegram_channel_id,
        )
        if not existing:
            return False
        deleted  = await self._db_repo.delete(obj=existing)
        return deleted 
    
    async def check_memberships(self, telegram_user_id: int, telegram_channel_id: list[int] | int) -> list[int]:

        if isinstance(telegram_channel_id, int):
            telegram_channel_id = [telegram_channel_id]
        elif not telegram_channel_id:
            return []
        
        return await self._db_repo.check_memberships(
            telegram_user_id=telegram_user_id, 
            telegram_channel_ids=telegram_channel_id,
        )


channel_membership_service = _ChannelMemberShipService()
