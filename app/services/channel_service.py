from typing import Optional, AsyncGenerator
from app.services.base import DbServiceBase
from app.repositories.db.channel_repo import ChannelSqlRepo
from app.schemas.channel import ChannelModelDomain

class _ChannelService(DbServiceBase):
    
    def __init__(self, db_repo: ChannelSqlRepo = ChannelSqlRepo()):  # TODO: add UserMongoRepo later
        super().__init__(db_repo=db_repo)
        self._db_repo: ChannelSqlRepo
    
    async def get_all_channels(self) -> AsyncGenerator[ChannelModelDomain | None]:
        return self._db_repo.get_all()
    
    async def get_channel(self, telegram_channel_id: int) -> ChannelModelDomain | None:
        return await self._db_repo.get_by_telegram_channel_id(telegram_channel_id=telegram_channel_id)
    
    async def get_channels_num(self) -> int:
        return await self._db_repo.get_records_count()
    
    async def add_channel(
        self, 
        telegram_channel_id: int,
        channel_name: str,
        channel_url: str,
    ) -> ChannelModelDomain | None:

        channel = await self.get_channel(telegram_channel_id=telegram_channel_id)
        if not channel:
            channel_domain = ChannelModelDomain(
                telegram_channel_id=telegram_channel_id,
                channel_name=channel_name,
                channel_url=channel_url,
            )
            channel = await self._db_repo.create(obj=channel_domain)
        
        return channel
        
    async def update_channel(
        self,
        telegram_channel_id: int,
        channel_name: Optional[str] = None,
        channel_url: Optional[str] = None,
    ) -> ChannelModelDomain | None:
        
        existing_channel  = await self.get_channel(telegram_channel_id=telegram_channel_id)
        
        if not existing_channel :
            return None
        
        channel_domain = ChannelModelDomain(
            id=existing_channel.id,
            telegram_user_id=telegram_channel_id,
            channel_name=existing_channel.channel_name if channel_name is None else channel_name,
            channel_url=existing_channel.channel_url if channel_url is None else channel_url,
        )
        
        update_channel_data = await self._db_repo.update(channel_domain)
        return update_channel_data
        
    async def delete_channel(self, telegram_channel_id: int) -> bool:
        existing_channel = await self.get_channel(telegram_channel_id=telegram_channel_id)
        if not existing_channel:
            return False
        return await self._db_repo.delete(existing_channel)


channel_service = _ChannelService()
