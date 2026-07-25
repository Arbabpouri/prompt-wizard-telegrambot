import random
from telethon import Button, types
from typing import List
from pydantic import BaseModel
from app.bot.keyboards.base import KeyboardCallbackBase
from app.schemas.prompt import PromptMetadataModelDomain


class PromptBannerKeyboard(KeyboardCallbackBase):
    
    prefix: str = 'p_banner'
    
    _emojis = [
        6044254523009012231,
        6044265981981757581,
        6044041995142306068,
        6044268631976578825,
        6044056550786469394,
        6043921061748151173,
    ]
    
    _buttons_color = [
        'primary',
        'danger',
        'success',
    ]
    
    class Actions:
        GET = 'get'

    class Kwargs(BaseModel):
        puid: str
        
    @classmethod
    def buttons(
        cls, 
        bot_username: str, 
        prompts_metadata: List[PromptMetadataModelDomain]
    ) -> List[List[Button]]:
        
        prompts_count = len(prompts_metadata)
        
        color = random.choice(cls._buttons_color)        
        emoji = random.choice(cls._emojis)

        all_buttons = [
            cls.url(
                text=prompts_metadata[i].name,
                url=f'https://t.me/{bot_username}/?start=prompt_{prompts_metadata[i].uid}',
                style=color,
                icon=emoji
            )
            for i in range(prompts_count)
        ]

        buttons = [
            all_buttons[i:i+2] 
            for i in range(0, len(all_buttons), 2)
        ]

        return buttons
