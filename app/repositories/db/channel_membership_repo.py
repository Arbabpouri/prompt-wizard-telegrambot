import abc
from sqlalchemy import select
from app.repositories.db.base import SqlRepoBase, MongoRepoBase
from app.schemas.channel import ChannelMemberShipModelDomain
from app.infrastructure.db.models.sql.channel import ChannelMemberShipSqlModel


class ChannelMemberShipRepoBase(abc.ABC):
    
    domain: ChannelMemberShipModelDomain = ChannelMemberShipModelDomain
    
    @abc.abstractmethod
    async def get_by_telegram_id(self, telegram_user_id: int, telegram_channel_id: int) -> ChannelMemberShipModelDomain | None:
        pass
    
    @abc.abstractmethod
    async def check_memberships(self, telegram_user_id: int, telegram_channel_ids: list[int]) -> list[int]:\
        pass


class ChannelMemberShipSqlRepo(SqlRepoBase[ChannelMemberShipModelDomain, ChannelMemberShipSqlModel], ChannelMemberShipRepoBase):
    
    model = ChannelMemberShipSqlModel
    
    def __init__(self):
        super().__init__()
    
    async def get_by_telegram_id(self, telegram_user_id: int, telegram_channel_id: int) -> ChannelMemberShipModelDomain | None:
        async with self._get_conn() as session:
            stmt = (
                select(self.model).
                where(self.model.telegram_user_id == telegram_user_id).
                where(self.model.telegram_channel_id == telegram_channel_id)
            )
            result = await session.execute(statement=stmt)
            membership = result.one_or_none()
            if not membership:
                return None
            membership = membership[0]
            user_joined_domain = self.domain.model_validate(membership)
            return user_joined_domain

    async def check_memberships(self, telegram_user_id: int, telegram_channel_ids: list[int]) -> list[int]:
        async with self._get_conn() as session:
            stmt = (
                select(self.model.telegram_channel_id).
                where(self.model.telegram_user_id == telegram_user_id).
                where(self.model.telegram_channel_id.in_(telegram_channel_ids))
            )
            result = await session.execute(statement=stmt)
            exiting_ids = set(result.scalars())
        
        return list(set(telegram_channel_ids) - exiting_ids)
