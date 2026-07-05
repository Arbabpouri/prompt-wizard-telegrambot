import abc
from sqlalchemy import select
from app.repositories.db.base import SqlRepoBase, MongoRepoBase
from app.schemas.channel import ChannelModelDomain
from app.infrastructure.db.models.sql.channel import ChannelSqlModel


class ChannelRepoBase(abc.ABC):
    
    domain: ChannelModelDomain = ChannelModelDomain
    
    @abc.abstractmethod
    async def get_by_telegram_channel_id(telegram_channel_id: int) -> ChannelModelDomain | None:
        pass
    

class ChannelSqlRepo(SqlRepoBase[ChannelModelDomain, ChannelSqlModel], ChannelRepoBase):
    
    model: ChannelSqlModel = ChannelSqlModel
    
    def __init__(self):
        super().__init__()
    
    async def get_by_telegram_channel_id(self, telegram_channel_id: int) -> ChannelModelDomain | None:
        async with self._get_conn() as session:
            stmt = select(self.model).where(self.model.telegram_channel_id == telegram_channel_id)
            result = await session.execute(statement=stmt)
            channel = result.one_or_none()
            
            if not channel:
                return None
            
            channel = channel[0]
            channel_domain = self.domain.model_validate(channel)
            return channel_domain 
