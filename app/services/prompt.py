from pathlib import Path
from typing import Optional, AsyncGenerator
from app.services.base import DbServiceBase
from app.repositories.db.prompt_repo import PromptSqlRepo, PromptMetadataSqlRepo
from app.schemas.prompt import PromptModelDomain, PromptMetadataModelDomain


class _PromptService(DbServiceBase):
    
    def __init__(self, db_repo: PromptSqlRepo = PromptSqlRepo()):
        super().__init__(db_repo)
        self._db_repo: PromptSqlRepo
    
    
    async def get_all_prompts(self) -> AsyncGenerator[PromptModelDomain | None]:
        return await self._db_repo.get_all()
    
    async def get_prompt(self, prompt_id: int) -> PromptModelDomain | None:
        return await self._db_repo.get_by_id(prompt_id=prompt_id)
    
    async def get_prompts_num(self) -> int:
        return await self._db_repo.get_records_count()
    
    async def add_prompt(
        self,
        title: str,
        example_image_path: Path,
    ) -> PromptModelDomain | None:
        
        prompt_domain = PromptModelDomain(
            title=title,
            example_image_path=example_image_path,
        )
        prompt = await self._db_repo.create(obj=prompt_domain)
        return prompt
    
    async def update_prompt(
        self,
        id: int,
        title: Optional[str] = None,
        example_image_path: Optional[Path] = None,
    ) -> PromptModelDomain | None:
        
        existing_prompt  = await self.get_prompt(prompt_id=id)
        
        if not existing_prompt:
            return None
        
        prompt_domain = PromptModelDomain(
            id=existing_prompt.id,
            title=existing_prompt.title if title is None else title,
            example_image_path=existing_prompt.example_image_path if example_image_path is None else example_image_path,
        )
        
        update_prompt_data = await self._db_repo.update(prompt_domain)
        return update_prompt_data
    
    async def delete_prompt(self, id: int) -> bool:
        return await self._db_repo.delete(prompt_id=id)


class _PromptMetadataService(DbServiceBase):
    
    def __init__(self, db_repo: PromptMetadataSqlRepo = PromptMetadataSqlRepo()):
        super().__init__(db_repo)
        self._db_repo: PromptMetadataSqlRepo
    
    
    async def get_prompt_metadata(self, uid: str) -> PromptMetadataModelDomain | None:
        return await self._db_repo.get_by_uid(uid=uid)

    async def get_prompt_with_prompt_id(self, prompt_id: int) -> AsyncGenerator[PromptMetadataModelDomain] | None:
        return await self._db_repo.get_by_prompt_id(prompt_id=prompt_id)

    async def get_all_prompt_metadata(self) -> AsyncGenerator[PromptMetadataModelDomain | None]:
        return await self._db_repo.get_all()
    
    async def get_prompt_metadata_num(self) -> int:
        return await self._db_repo.get_records_count()
    
    async def add_prompt_metadata(
        self,
        name: str,
        prompt_text: str,
        prompt_id: int,
    ) -> PromptMetadataModelDomain | None:
        
        prompt_metadata_domain = PromptMetadataModelDomain(
            name=name,
            prompt_text=prompt_text,
            prompt_id=prompt_id,
        )
        prompt_metadata = await self._db_repo.create(obj=prompt_metadata_domain)
        return prompt_metadata
    
    async def update_prompt_metadata(
        self,
        uid: str,
        name: Optional[str] = None,
        prompt_text: Optional[str] = None,
        prompt_id: Optional[int] = None,
    ) -> PromptMetadataModelDomain | None:
        
        existing_prompt_metadata  = await self.get_prompt_metadata(uid=uid)
        
        if not existing_prompt_metadata:
            return None
        
        prompt_metadata_domain = PromptMetadataModelDomain(
            uid=existing_prompt_metadata.uid,
            name=existing_prompt_metadata.name if name is None else name,
            prompt_text=existing_prompt_metadata.prompt_text if prompt_text is None else prompt_text,
            prompt_id=existing_prompt_metadata.prompt_id if prompt_id is None else prompt_id,
        )
        
        update_prompt_metadata_data = await self._db_repo.update(prompt_metadata_domain)
        return update_prompt_metadata_data
    
    async def delete_prompt_metadata(self, uid: str) -> bool:
        return await self._db_repo.delete(uid=uid)


prompt_service = _PromptService()
prompt_metadata_service = _PromptMetadataService()
