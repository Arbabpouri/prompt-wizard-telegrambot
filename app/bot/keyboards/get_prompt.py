from telethon import Button
from typing import List
from pydantic import BaseModel
from app.bot.keyboards.base import KeyboardCallbackBase
from app.schemas.prompt import PromptMetadataModelDomain


class PromptBannerKeyboard(KeyboardCallbackBase):
    
    prefix: str = 'p_banner'
    
    class Actions:
        GET = 'get'

    class Kwargs(BaseModel):
        puid: str
        
    @classmethod
    def buttons(cls, bot_username: str, prompts_metadata: List[PromptMetadataModelDomain]) -> List[List[Button]]:
        
        prompts_count = len(prompts_metadata)

        all_buttons = [
            cls.url(
                text=prompts_metadata[i].name,
                url=f'https://t.me/{bot_username}/?start=prompt_{prompts_metadata[i].uid}'
            )
            for i in range(prompts_count)
        ]

        buttons = [
            all_buttons[i:i+2] 
            for i in range(0, len(all_buttons), 2)
        ]

        return buttons
