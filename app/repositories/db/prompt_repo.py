import os
import abc
from typing import AsyncGenerator, Type
from sqlalchemy import select
from app.repositories.db.base import SqlRepoBase
from app.infrastructure.db.models.sql.prompt import PromptSqlModel, PromptMetadataSqlModel
from app.schemas.prompt import PromptModelDomain, PromptMetadataModelDomain


class PromptBaseRepo(abc.ABC):
    domain: PromptModelDomain = PromptModelDomain
    
    @abc.abstractmethod
    async def get_by_uid(self, uid: str) -> PromptModelDomain | None:
        pass


class PromptMetadataBaseRepo(abc.ABC):
    domain: PromptMetadataModelDomain = PromptMetadataModelDomain
    
    @abc.abstractmethod
    async def get_by_uid(self, uid: str) -> PromptMetadataModelDomain | None:
        pass
    
    @abc.abstractmethod
    async def get_by_prompt_id(self, prompt_id: int) -> AsyncGenerator[PromptMetadataModelDomain] | None:
        pass


class PromptSqlRepo(SqlRepoBase[PromptModelDomain, PromptSqlModel], PromptBaseRepo):
    
    model: Type[PromptSqlModel] = PromptSqlModel
    
    def __init__(self):
        super().__init__()
        
    
    async def get_by_uid(self, uid: str) -> PromptModelDomain | None:
        
        async with self._get_conn() as session:
            query = select(self.model).where(self.model.uid == uid)
            result = await session.execute(query)
            prompt = result.scalar_one_or_none()
            if prompt:
                return self.domain.model_validate(prompt)
            return None

    async def delete(self, obj: PromptModelDomain):
        if os.path.isfile(obj.example_image_path):
            os.remove(obj.example_image_path)
        return await super().delete(obj)
    


class PromptMetadataSqlRepo(SqlRepoBase[PromptMetadataModelDomain, PromptMetadataSqlModel], PromptMetadataBaseRepo):
    
    model: Type[PromptMetadataSqlModel] = PromptMetadataSqlModel
    
    def __init__(self):
        super().__init__()
    
    async def get_by_uid(self, uid: str) -> PromptMetadataModelDomain | None:
        
        async with self._get_conn() as session:
            query = select(self.model).where(self.model.uid == uid)
            result = await session.execute(query)
            prompt_metadata = result.scalar_one_or_none()
            if prompt_metadata:
                return self.domain.model_validate(prompt_metadata)
            return None
    
    async def get_by_prompt_id(self, prompt_id: int) -> AsyncGenerator[PromptMetadataModelDomain] | None:
        async with self._get_conn() as session:
            query = select(self.model).where(self.model.prompt_id == prompt_id)
            result = await session.execute(query)
            for item in result.scalars():
                yield self.domain.model_validate(item)
