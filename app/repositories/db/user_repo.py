import abc
from datetime import datetime
from typing import AsyncGenerator, Optional
from sqlalchemy import select, update
from sqlalchemy.sql import func
from app.repositories.db.base import SqlRepoBase, MongoRepoBase
from app.infrastructure.db.models.sql.user import UserSqlModel
from app.schemas.user import UserModelDomain

class UserRepoBase(abc.ABC):
    
    domain = UserModelDomain
    
    @abc.abstractmethod
    async def get_by_telegram_user_id(self, telegram_user_id: int) -> UserModelDomain | None:
        pass
    
    @abc.abstractmethod
    async def get_admins(self) -> list[UserModelDomain]:
        pass
    
    @abc.abstractmethod
    async def update_users_balance(self, new_balance: int) -> AsyncGenerator[UserModelDomain, None]:
        pass
    
    @abc.abstractmethod
    async def get_all_telegram_user_ids(self) -> list[int]:
        pass
    
    @abc.abstractmethod
    async def get_user_with_referral_code(self, referral_code: str) -> UserModelDomain | None:
        pass

    @abc.abstractmethod
    async def get_user_with_last_check_membership_datetime(
        self, 
        from_datetime: Optional[datetime] = None, 
        to_datetime: Optional[datetime] = None,
    ) -> AsyncGenerator[UserModelDomain, None]:
        pass

    @abc.abstractmethod
    async def get_user_count_by_datetime(self, from_datetime: datetime) -> int:
        pass


class UserSqlRepo(SqlRepoBase[UserModelDomain, UserSqlModel], UserRepoBase):
    
    model = UserSqlModel
    
    def __init__(self):
        super().__init__()
    
    async def get_by_telegram_user_id(self, telegram_user_id: int) -> UserModelDomain | None:
        async with self._get_conn() as session:
            stmt = select(self.model).where(self.model.telegram_user_id == telegram_user_id)
            result = await session.execute(statement=stmt)
            user = result.one_or_none()
            
            if not user:
                return None
            
            user = user[0]
            user_domain = self.domain.model_validate(user)
            return user_domain

    async def get_user_with_referral_code(self, referral_code: str) -> UserModelDomain | None:
        async with self._get_conn() as session:
            stmt = select(self.model).where(self.model.referral_code == referral_code)
            result = await session.execute(statement=stmt)
            user = result.one_or_none()
            
            if not user:
                return None
            
            user = user[0]
            user_domain = self.domain.model_validate(user)
            return user_domain

    async def get_admins(self) -> AsyncGenerator[UserModelDomain, None]:
        async with self._get_conn() as session:
            stmt = select(self.model).where(self.model.is_admin.is_(True))
            result = await session.execute(statement=stmt)
            for admin in result.scalars():
                yield self.domain.model_validate(admin)

    async def get_user_with_last_check_membership_datetime(
        self, 
        from_datetime: Optional[datetime] = None, 
        to_datetime: Optional[datetime] = None,
    ) -> AsyncGenerator[UserModelDomain, None]:
        
        if not from_datetime and not to_datetime:
            yield self.get_all()
        
        async with self._get_conn() as session:
            stmt = select(self.model)
            
            if from_datetime:
                stmt = stmt.where(self.model.last_datetime_membership_check >= from_datetime)
            if to_datetime:
                stmt = stmt.where(self.model.last_datetime_membership_check <= to_datetime)
            
            result = await session.execute(statement=stmt)
            for user in result.scalars():
                yield user

    async def get_user_count_by_datetime(self, from_datetime: Optional[datetime] = None, to_datetime: Optional[datetime] = None) -> int:

        async with self._get_conn() as session:
            stmt = select(func.count(self.model.id))

            if from_datetime:
                stmt = stmt.where(self.model.created_datetime >= from_datetime)

            if to_datetime:
                stmt = stmt.where(self.model.created_datetime <= to_datetime)

            result = await session.execute(stmt)
            return result.scalar_one()

    async def update_users_balance(self, amount: int) -> AsyncGenerator[UserModelDomain, None]:
        async with self._get_conn() as session:
            stmt = update(self.model).values(balance=self.model.balance + amount).returning(self.model)
            result = await session.execute(statement=stmt)
            
            for user in result.scalars():
                yield self.domain.model_validate(obj=user)

    async def get_all_telegram_user_ids(self) -> AsyncGenerator[int, None]:
        async with self._get_conn() as session:
            stmt = select(self.model.telegram_user_id)
            result = await session.execute(statement=stmt)
            
            for telegram_user_id in result.scalars():
                yield telegram_user_id
