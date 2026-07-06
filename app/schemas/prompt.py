from pydantic import BaseModel
from typing import List
from app.schemas.base import DomainBase


class PromptMetadataModelDomain(DomainBase):
    uid: str | None = None
    name: str
    prompt_text: str
    prompt_id: int


class PromptModelDomain(DomainBase):
    uid: str | None = None
    title: str
    example_image_path: str
    prompts: List[PromptMetadataModelDomain] = []


class PromptMetadataCacheDomain(BaseModel):
    name_id: int
    prompt_text_id: int | None = None


class PromptCacheDomain(BaseModel):
    admin_id: int
    image_id: int | None = None
    title_id: int | None = None
    prompts: List[PromptMetadataCacheDomain] = []
