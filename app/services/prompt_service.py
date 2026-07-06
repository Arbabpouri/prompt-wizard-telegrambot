from pathlib import Path
from typing import Optional, AsyncGenerator
from app.services.base import DbServiceBase
from app.repositories.db.prompt_repo import PromptSqlRepo, PromptMetadataSqlRepo
from app.schemas.prompt import PromptModelDomain, PromptMetadataModelDomain, PromptCacheDomain, PromptMetadataCacheDomain
from app.repositories.fsm.prompt_cache_repo import PromptCacheRepo


class _PromptService(DbServiceBase):
    
    def __init__(self, db_repo: PromptSqlRepo = PromptSqlRepo()):
        super().__init__(db_repo)
        self._db_repo: PromptSqlRepo
        self._cache_repo = PromptCacheRepo()
    
    
    async def get_all_prompts(self) -> AsyncGenerator[PromptModelDomain | None]:
        return await self._db_repo.get_all()
    
    async def get_prompt(self, prompt_id: int) -> PromptModelDomain | None:
        return await self._db_repo.get_by_id(id=prompt_id)
    
    async def get_prompt_by_uid(self, prompt_uid: str) -> PromptModelDomain | None:
        return await self._db_repo.get_by_uid(uid=prompt_uid)
    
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
        
        existing_prompt = await self.get_prompt(prompt_id=id)
        if not existing_prompt:
            return False
        return await self._db_repo.delete(existing_prompt)

    async def add_new_prompt_cache(
        self, 
        admin_id: int,
        image_example_message_id: int | None = None,
        prompt_title: str | None = None,
    ) -> PromptCacheDomain | None:
        
        data = PromptCacheDomain(
            admin_id=admin_id,
            image_id=image_example_message_id,
            title_id=prompt_title,
        )
        return await self._cache_repo.set(identifier=int(admin_id), obj=data)
        
    async def add_new_prompt_metadata_cache(self, admin_id: int, name_id: int | None = None, text_id: int | None = None) -> PromptCacheDomain | None:
        
        prompt = await self.get_prompt_cache(admin_id=int(admin_id))
        
        if not prompt:
            return None
        
        if text_id:
            for i in range(len(prompt.prompts) - 1, -1, -1):
                if prompt.prompts[i].prompt_text_id is None:
                    prompt.prompts[i].prompt_text_id = text_id
                    break
        elif name_id:
            prompt.prompts.append(PromptMetadataCacheDomain(name_id=name_id))
        else:
            return None
            
        return await self._cache_repo.set(identifier=int(admin_id), obj=prompt)   
        
    async def get_prompt_cache(self, admin_id: int):
        return await self._cache_repo.get(identifier=int(admin_id))
    
    async def remove_prompt_cache(self, admin_id: int) -> bool:
        return await self._cache_repo.delete(identifier=int(admin_id))
    

class _PromptMetadataService(DbServiceBase):
    
    def __init__(self, db_repo: PromptMetadataSqlRepo = PromptMetadataSqlRepo()):
        super().__init__(db_repo)
        self._db_repo: PromptMetadataSqlRepo
    
    
    async def get_prompt_metadata(self, uid: str) -> PromptMetadataModelDomain | None:
        return await self._db_repo.get_by_uid(uid=uid)

    async def get_prompt_with_prompt_id(self, prompt_id: int) -> PromptMetadataModelDomain | None:
        return await self._db_repo.get_by_prompt_id(prompt_id=prompt_id)

    async def get_prompt_with_uid(self, prompt_uid: str) -> PromptMetadataModelDomain | None:
        return await self._db_repo.get_by_uid(uid=prompt_uid)
    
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
        existing_prompt = await self.get_prompt_with_uid(prompt_id=uid)
        if not existing_prompt:
            return False
        return await self._db_repo.delete(existing_prompt)


prompt_service = _PromptService()
prompt_metadata_service = _PromptMetadataService()
