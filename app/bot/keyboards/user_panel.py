from telethon import types
from app.core.i18n import _
from app.bot.keyboards.base import KeyboardCallbackBase
from app.schemas.channel import ChannelModelDomain


class ChannelMembership(KeyboardCallbackBase):
    prefix: str = "cms"
    
    class Actions:
        CHECK = "check"
    
    @classmethod
    def buttons(cls, channels: list[ChannelModelDomain]) -> list[list[types.KeyboardButtonCallback | types.KeyboardButtonUrl]] | None:
        
        if not channels:
            return None
        
        buttons = []
        
        for channel in channels:
            buttons.append(
                [
                    cls.url(text=channel.channel_name, url=channel.channel_url),
                ]
            )
        
        buttons.append(
            [
                cls.inline(text=_("🔃 Check Membership"), action=cls.Actions.CHECK),
            ]
        )
        
        return buttons
