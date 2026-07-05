import asyncio
from typing import AsyncGenerator, Optional
from app.core.settings import settings
from app.services.base import DbServiceBase
from app.schemas.settings import SettingsModelDomain
from app.repositories.db.settings_repo import SettingsSqlRepo


class _SettingsService(DbServiceBase):
    
    def __init__(self, db_repo: SettingsSqlRepo = SettingsSqlRepo()):
        self._db_repo = db_repo
        self._referral_bonus: Optional[int] = None
        self._start_bonus: Optional[int] = None

    async def referral_bonus(self) -> int:
        if self._referral_bonus is None:
            settings_exist = await self.get_first()
            if settings_exist:
                self._referral_bonus = settings_exist.referral_bonus
            else:
                self._referral_bonus = settings.default_referral_bonus
        return self._referral_bonus

    async def get_start_bonus(self) -> int:
        if self._start_bonus is None:
            settings_exist = await self.get_first()
            if settings_exist:
                self._start_bonus = settings_exist.start_bonus
            else:
                self._start_bonus = settings.default_start_bonus
        return self._start_bonus
    
    async def get_by_id(self, id: int) -> SettingsModelDomain | None:
        return await self._db_repo.get_by_id(id=id)
    
    async def get_first(self) -> SettingsModelDomain | None:
        return await self._db_repo.get_first()

    async def get_all(self) -> AsyncGenerator[SettingsModelDomain, None]:
        return await self._db_repo.get_all()
    
    async def add_settings(
        self, 
        referral_bonus: Optional[int] = settings.default_referral_bonus, 
        start_bonus: Optional[int] = settings.default_start_bonus,
    ) -> SettingsModelDomain | None:
        
        settings_exist = await self.get_first()
        if settings_exist:
            return await self.update_settings(
                referral_bonus=referral_bonus, 
                start_bonus=start_bonus
            )
        
        settings_domain = SettingsModelDomain(
            referral_bonus=referral_bonus,
            start_bonus=start_bonus,
        )
        created = await self._db_repo.create(obj=settings_domain)
        
        if created:
            self._referral_bonus = referral_bonus
            self._start_bonus = start_bonus
        
        return created
    
    async def update_settings(
        self, 
        referral_bonus: Optional[int] = None, 
        start_bonus: Optional[int] = None
    ) -> SettingsModelDomain | None:
        
        settings_exist = await self.get_first()
        if not settings_exist:
            return None
        
        settings_domain = SettingsModelDomain(
            id=settings_exist.id,
            referral_bonus=settings_exist.referral_bonus if referral_bonus is None else referral_bonus,
            start_bonus=settings_exist.start_bonus if start_bonus is None else start_bonus,
        )

        updated = await self._db_repo.update(obj=settings_domain)
        if updated:
            self._referral_bonus = settings_domain.referral_bonus
            self._start_bonus = settings_domain.start_bonus
        return updated
    
    async def delete_settings(self, id: int) -> bool:
        settings_exist = await self.get_by_id(id=id)
        if not settings_exist:
            return False
        return await self._db_repo.delete(obj=settings_exist)
    

settings_service = _SettingsService()
