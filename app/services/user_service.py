from datetime import datetime, timezone
from typing import Optional, AsyncGenerator
from app.services.base import DbServiceBase
from app.repositories.db.user_repo import UserSqlRepo
from app.repositories.fsm.user_cach_repo import UserCacheRepo
from app.schemas.user import UserCacheDomain
from app.schemas.user import UserModelDomain
from app.core.settings import settings

class _UserService(DbServiceBase):
    
    def __init__(self, db_repo: UserSqlRepo = UserSqlRepo()):  # TODO: add UserMongoRepo later
        self._db_repo = db_repo
        self._cache_repo = UserCacheRepo()
        
    async def is_admin(self, telegram_user_id: int) -> bool:
        user = await self.get_user(telegram_user_id=telegram_user_id)
        return user.is_admin if user else False
    
    async def is_banned(self, telegram_user_id: int) -> bool:
        user = await self.get_user(telegram_user_id=telegram_user_id)
        return user.is_banned if user else False
    
    async def get_user(self, telegram_user_id: int) -> UserModelDomain | None:
        return await self._db_repo.get_by_telegram_user_id(telegram_user_id=telegram_user_id)
    
    async def get_user_with_referral_code(self, referral_code: str) -> UserModelDomain | None:
        return await self._db_repo.get_user_with_referral_code(referral_code=referral_code)
    
    async def get_user_num(self, is_admin: Optional[bool] = None, is_banned: Optional[bool] = None) -> int:
        fields = {}
        if is_admin is not None:
            fields["is_admin"] = is_admin
        if is_banned is not None:
            fields["is_banned"] = is_banned
        return await self._db_repo.get_records_count(**fields)
    
    async def get_user_count_by_datetime(self, from_datetime: Optional[datetime] = None, to_datetime: Optional[datetime] = None) -> int:
        
        if from_datetime and not to_datetime:
            to_datetime = datetime.now(timezone.utc)
        return await self._db_repo.get_user_count_by_datetime(from_datetime=from_datetime, to_datetime=to_datetime)
    
    async def update_users_balance(self, amount: int) -> AsyncGenerator[UserModelDomain, None]:
        return self._db_repo.update_users_balance(amount=int(amount))

    async def get_all_telegram_user_ids(self) -> AsyncGenerator[int, None]:
        return self._db_repo.get_all_telegram_user_ids()
    
    async def get_admins(self) -> AsyncGenerator[UserModelDomain, None]: # type: ignore
        return self._db_repo.get_admins()
    
    async def add_user(
        self, 
        telegram_user_id: int, 
        balance: Optional[int] = 0, 
        is_admin: Optional[bool] = False,
        is_banned: Optional[bool] = False,
        language: Optional[str] = settings.default_lang,
        referred_by: Optional[int] = None,
        referral_reward_given: Optional[bool] = None,
    ) -> UserModelDomain | None:

        user = await self.get_user(telegram_user_id=telegram_user_id)
        if not user:
            user_domain = UserModelDomain(
                telegram_user_id=telegram_user_id,
                balance=balance,
                is_admin=is_admin,
                is_banned=is_banned,
                language=language,
                referred_by=referred_by,
                referral_reward_given=referral_reward_given,
            )
            user = await self._db_repo.create(obj=user_domain)
        
        return user
        
    async def update_user(
        self,
        telegram_user_id: int,
        balance: Optional[int] = None,
        is_admin: Optional[bool] = None,
        is_banned: Optional[bool] = None,
        language: Optional[str] = None,
        referral_reward_given: Optional[bool] = None,
        last_datetime_membership_check: Optional[datetime] = None,
    ) -> UserModelDomain | None:
        
        existing_user  = await self.get_user(telegram_user_id=telegram_user_id)
        
        if not existing_user :
            return None
        
        user_domain = UserModelDomain(
            id=existing_user.id,
            telegram_user_id=telegram_user_id,
            balance=existing_user.balance if balance is None else balance,
            is_admin=existing_user.is_admin if is_admin is None else is_admin,
            is_banned=existing_user.is_banned if is_banned is None else is_banned,
            language=existing_user.language if language is None else language,
            referral_reward_given=existing_user.referral_reward_given if referral_reward_given is None else referral_reward_given,
            last_datetime_membership_check=existing_user.last_datetime_membership_check if last_datetime_membership_check is None else last_datetime_membership_check
        )
        
        update_user_data = await self._db_repo.update(user_domain)
        return update_user_data
        
    async def delete_user(self, telegram_user_id: int) -> bool:
        existing_user = await self.get_user(telegram_user_id=telegram_user_id)
        if not existing_user:
            return False
        return await self._db_repo.delete(existing_user)

    async def get_user_cache(self, telegram_user_id: int) -> UserCacheDomain | None:
        return await self._cache_repo.get(identifier=int(telegram_user_id))
        
    async def set_user_cache(self, telegram_user_id: int, state: int, target: int | str | None = None) -> UserCacheDomain | None:
        data = UserCacheDomain(
            state=int(state),
            target=target,
        )
        return await self._cache_repo.set(identifier=int(telegram_user_id), obj=data)
    
    async def delete_user_cache(self, telegram_user_id: int) -> bool:
        await self._cache_repo.delete(identifier=int(telegram_user_id))

    async def get_user_with_last_check_membership_datetime(
        self, 
        from_datetime: Optional[datetime] = None, 
        to_datetime: Optional[datetime] = None,
    ) -> AsyncGenerator[UserModelDomain, None]:
        return await self._db_repo.get_user_with_last_check_membership_datetime(from_datetime=from_datetime, to_datetime=to_datetime)


user_service = _UserService()
