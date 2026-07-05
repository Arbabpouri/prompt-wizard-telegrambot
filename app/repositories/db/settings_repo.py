import abc
from typing import Type
from sqlalchemy import select
from app.repositories.db.base import SqlRepoBase
from app.infrastructure.db.models.sql.settings import SettingSqlModel

from app.schemas.settings import SettingsModelDomain


class SettingsBaseRepo(abc.ABC):
    domain: SettingsModelDomain = SettingsModelDomain
    
    @abc.abstractmethod
    async def get_first(self) -> SettingsModelDomain | None:
        pass


class SettingsSqlRepo(SqlRepoBase[SettingsModelDomain, SettingSqlModel], SettingsBaseRepo):
    
    model: Type[SettingSqlModel] = SettingSqlModel
    
    def __init__(self):
        super().__init__()

    async def get_first(self) -> SettingsModelDomain | None:
        
        async with self._get_conn() as session:
            stmt = select(self.model).order_by(self.model.id.desc())
            result = await session.execute(stmt)
            setting = result.scalar_one_or_none()
            if setting:
                return self.domain.model_validate(setting)
            return None
