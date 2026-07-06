from pydantic import BaseModel
from typing import List
from telethon import Button
from app.core.i18n import _
from app.bot.keyboards.base import KeyboardTextBase, KeyboardCallbackBase
from app.constants.text_common import ButtonsTexts
from app.schemas.channel import ChannelModelDomain


class AdminPanelKeyboard(KeyboardTextBase):

    class Texts:
        BOT_STATS = _("📊 Bot Statistics")
        ADMIN_MANAGEMENT = _("🛡 Admin Management")
        USER_MANAGEMENT = _("👥 User Management")
        CHANNEL_MANAGEMENT = _("📢 Channel Management")
        BROADCAST_MESSAGE_PANEL = _("✉️ Broadcast Message")
        SETTINGS_MANAGEMENT = _("⚙️ Bot Settings")
        PROMPT_MANAGMENT = _("🧠 Prompt Managment")

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.BOT_STATS))],
            [
                cls.text(_(cls.Texts.ADMIN_MANAGEMENT)),
                cls.text(_(cls.Texts.USER_MANAGEMENT)),
            ],
            [cls.text(_(cls.Texts.CHANNEL_MANAGEMENT))],
            [cls.text(_(cls.Texts.BROADCAST_MESSAGE_PANEL))],
            [cls.text(_(cls.Texts.SETTINGS_MANAGEMENT)), cls.text(_(cls.Texts.PROMPT_MANAGMENT))],
        ]


class AdminManagementKeyboard(KeyboardTextBase):

    class Texts:
        VIEW = _("👤 View Admins")
        ADD = _("➕ Add Admin")
        REMOVE = _("➖ Remove Admin")
        BACK = ButtonsTexts.BACK_TO_ADMIN_PANEL

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.VIEW))],
            [
                cls.text(_(cls.Texts.ADD)),
                cls.text(_(cls.Texts.REMOVE)),
            ],
            [cls.text(_(cls.Texts.BACK))],
        ]


class UserManagementKeyboard(KeyboardTextBase):

    class Texts:
        SEARCH = _("🔎 Search User")
        BAN = _("🚫 Ban User")
        UNBAN = _("✅ Unban User")
        INCREASE_BALANCE = _("💰 Increase Balance")
        DECREASE_BALANCE = _("💸 Decrease Balance")
        GIVE_BALANCE_TO_ALL = _("🎁 Give Balance to All")
        TAKE_BALANCE_FROM_ALL = _("⚡ Take Balance from All")
        BACK = ButtonsTexts.BACK_TO_ADMIN_PANEL

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.SEARCH))],
            [
                cls.text(_(cls.Texts.BAN)),
                cls.text(_(cls.Texts.UNBAN)),
            ],
            [
                cls.text(_(cls.Texts.INCREASE_BALANCE)),
                cls.text(_(cls.Texts.DECREASE_BALANCE)),
            ],
            [
                cls.text(_(cls.Texts.GIVE_BALANCE_TO_ALL)),
                cls.text(_(cls.Texts.TAKE_BALANCE_FROM_ALL)),
            ],
            [cls.text(_(cls.Texts.BACK))],
        ]


class BroadcastMessagePanelKeyboard(KeyboardTextBase):

    class Texts:
        SEND_TO_USER = _("📤 Send to One User")
        SEND_TO_USERS = _("📤 Send to All Users")
        FORWARD_TO_USER = _("🔁 Forward to One User")
        FORWARD_TO_USERS = _("🔁 Forward to All Users")
        BACK = ButtonsTexts.BACK_TO_ADMIN_PANEL

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [
                cls.text(_(cls.Texts.SEND_TO_USER)),
                cls.text(_(cls.Texts.SEND_TO_USERS)),
            ],
            [
                cls.text(_(cls.Texts.FORWARD_TO_USER)),
                cls.text(_(cls.Texts.FORWARD_TO_USERS)),
            ],
            [
                cls.text(_(cls.Texts.BACK)),
            ]
        ]


class ChannelManagementKeyboard(KeyboardCallbackBase):
    
    prefix: str = "ch"

    class Actions:
        ADD = "add"
        REMOVE = "remove"
    
    class Kwargs(BaseModel):
        cid: int


    @classmethod
    def buttons(cls, channels: list[ChannelModelDomain]):
        buttons = []
        
        for channel in channels:
            buttons.append(
                [
                    cls.url(
                        text=channel.channel_name, 
                        url=channel.channel_url
                    ),
                    cls.inline(
                        text=_("Delete Channel 🗑."), 
                        action=cls.Actions.REMOVE, 
                        kwargs=cls.Kwargs(cid=channel.telegram_channel_id),
                    ),
                ]
            )

        buttons.append(
            [
                cls.inline(text=_("➕ Add New Channel"), action=cls.Actions.ADD),
            ]
        )
        
        return buttons


class SettingsManagementKeyboard(KeyboardTextBase):
    
    class Texts:
        CHANGE_REFERRAL_BONUS = _("🔄 Change Referral Bonus")
        CHANGE_START_BONUS = _("🔄 Change Start Bonus")
        BACK_TO_ADMIN_PANEL = ButtonsTexts.BACK_TO_ADMIN_PANEL
    
    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.CHANGE_REFERRAL_BONUS))],
            [cls.text(_(cls.Texts.CHANGE_START_BONUS))],
            [cls.text(_(cls.Texts.BACK_TO_ADMIN_PANEL))],
        ]


class BackToSettingsManagementKeyboard(KeyboardTextBase):

    class Texts:
        BACK_TO_SETTINGS_MANAGMENT = _("🔙 Back to Settings Management")

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.BACK_TO_SETTINGS_MANAGMENT)),]
        ]


class BackToAdminManagementKeyboard(KeyboardTextBase):

    class Texts:
        BACK_TO_ADMIN_MANAGEMENT = _("🔙 Back to Admin Management")

    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [
                cls.text(_(cls.Texts.BACK_TO_ADMIN_MANAGEMENT)),
            ]
        ]


class BackToUserManagementKeyboard(KeyboardTextBase):
    
    class Texts:
        BACK_TO_USER_MANAGEMENT = _("🔙 Back to User Management")

    
    @classmethod
    def buttons(cls):
        return [
            [
                cls.text(_(cls.Texts.BACK_TO_USER_MANAGEMENT)),
            ]
        ]


class BackToBroadcastPanelKeyboard(KeyboardTextBase):
    
    class Texts:
        BACK_TO_BROADCAST_PANEL = _("🔙 Back to Broadcast Panel")

    
    @classmethod
    def buttons(cls):
        return [
            [
                cls.text(_(cls.Texts.BACK_TO_BROADCAST_PANEL)),
            ]
        ]


class BackToChannelManagementKeyboard(KeyboardTextBase):
    
    class Texts:
        BACK_TO_CHANNEL_MANAGEMENT = _("🔙 Back to Channel Management")

    
    @classmethod
    def buttons(cls):
        return [
            [
                cls.text(_(cls.Texts.BACK_TO_CHANNEL_MANAGEMENT)),
            ]
        ]


class PromptManagmentKeyboard(KeyboardTextBase):
    
    class Texts:
        ADD = _("➕ Add New Prompt")
        SHOW_ALL = _("📜 Show All Prompts (sub prompts)")
        SHOW_SINGLE = _("📖 Show Single Prompt")
        BACK_TO_ADMIN_PANEL = ButtonsTexts.BACK_TO_ADMIN_PANEL
    
    @classmethod
    def buttons(cls) -> List[List[Button]]:
        return [
            [cls.text(_(cls.Texts.ADD))],
            [
                cls.text(_(cls.Texts.SHOW_ALL)),
                cls.text(_(cls.Texts.SHOW_SINGLE))
            ],
            [cls.text(_(cls.Texts.BACK_TO_ADMIN_PANEL))],
        ]


class BackToPromptManagmentKeyboard(KeyboardTextBase):
    
    class Texts:
        BACK_TO_PROMPT_MANAGEMENT = _("🔙 Back to Prompt Management")

    
    @classmethod
    def buttons(cls):
        return [
            [
                cls.text(_(cls.Texts.BACK_TO_PROMPT_MANAGEMENT)),
            ]
        ]


class BackToPromptManagmentOrSubmit(KeyboardTextBase):
    
    class Texts:
        SUBMIT = _("✅ Submit")
        BACK_TO_PROMPT_MANAGEMENT = _("🔙 Back to Prompt Management")

    
    @classmethod
    def buttons(cls):
        return [
            [cls.text(_(cls.Texts.SUBMIT))],
            [cls.text(_(cls.Texts.BACK_TO_PROMPT_MANAGEMENT)),]
        ]
        

class RemovePrompt(KeyboardCallbackBase):
    prefix: str = "rm_prompt"

    class Actions:
        REMOVE = "rm"
    
    class Kwargs(BaseModel):
        pid: str
        
    
    @classmethod
    def button(cls, prompt_id: str):
        return cls.inline(
            text=_("🗑 Remove Prompt (remove all sub prompts)"),
            action=cls.Action.REMOVE,
            kwargs=cls.Kwargs(pid=prompt_id),
        )


class RemovePromptMetadata(KeyboardCallbackBase):
    
    prefix: str = "rm_prompt_md"
    
    class Actions:
        REMOVE = "rm"
    
    class Kwargs(BaseModel):
        pid: str
        
    
    @classmethod
    def button(cls, prompt_id: str):
        return cls.inline(
            text=_("🗑 Remove Prompt"),
            action=cls.Action.REMOVE,
            kwargs=cls.Kwargs(pid=prompt_id),
        )
