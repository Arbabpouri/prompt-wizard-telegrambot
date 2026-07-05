from pydantic import BaseModel


class PromptModelDomain(BaseModel):
    id: int
    prompt: str


class PromptMetadataModelDomain(BaseModel):
    id: int
    uid: str
    name: str
    prompt_text: str
    prompt_id: int
