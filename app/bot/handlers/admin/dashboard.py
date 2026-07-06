from typing import Dict, Optional, Type
from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.commands import Commands
from app.bot.keyboards import admin_panel as admin_panel_keyboards
from app.bot.keyboards.base import KeyboardCallbackBase, KeyboardTextBase
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.constants.text_common import Messages


logger = get_logger(__file__)


async def admin_dashboard(event: Message) -> None:
    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = None
            
            # Define the mapping of commands to panels and their corresponding classes and texts, user _ function for translation
            ADMIN_PANELS: Dict[str, Dict[str, str | Type[KeyboardTextBase | KeyboardCallbackBase] | None]] = {
                Commands.CMD_ADMIN: {
                    "class": admin_panel_keyboards.AdminPanelKeyboard,
                    "text": _(
                        "<b>👋 Welcome Admin!</b>\n\n"
                        "This is your <i>Main Dashboard</i>.\n"
                        "Manage your channels, users, and broadcast messages all from here. 🚀"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.ADMIN_MANAGEMENT): {
                    "class": admin_panel_keyboards.AdminManagementKeyboard,
                    "text": _(
                        "<b>🛠 Admin Management Panel</b>\n\n"
                        "Here you can add or remove admins, and control access permissions. 🔑"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.USER_MANAGEMENT): {
                    "class": admin_panel_keyboards.UserManagementKeyboard,
                    "text": _(
                        "<b>👥 User Management Panel</b>\n\n"
                        "View, manage, or block users. Keep your community safe and organized. ✅"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.BROADCAST_MESSAGE_PANEL): {
                    "class": admin_panel_keyboards.BroadcastMessagePanelKeyboard,
                    "text": _(
                        "<b>📢 Broadcast Panel</b>\n\n"
                        "Send messages to all users or target groups. Reach your audience instantly! ✉️"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.CHANNEL_MANAGEMENT): {
                    "class": admin_panel_keyboards.ChannelManagementKeyboard,
                    "text": _(
                        "<b>📺 Channel Management Panel</b>\n\n"
                        "Manage channels, posts, and permissions. Keep your content organized. 📝"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.SETTINGS_MANAGEMENT): {
                    "class": admin_panel_keyboards.SettingsManagementKeyboard,
                    "text": _(
                        "<b>⚙️ Settings Panel</b>\n\n"
                        "Configure bot settings, preferences, and other options to customize your experience. 🛠"
                    ),
                },
                _(admin_panel_keyboards.AdminPanelKeyboard.Texts.PROMPT_MANAGMENT): {
                    "class": admin_panel_keyboards.PromptManagmentKeyboard,
                    "text": _(
                        "<b>💡 Prompt Management Panel</b>\n\n"
                        "Manage prompts, templates, and user interactions. Enhance user engagement. ✨"
                    ),
                }
            }

            command = event.message.message
            panel_info = ADMIN_PANELS.get(command)
            
            if not panel_info:
                message = _(Messages.INVALID_COMMAND)
                buttons = admin_panel_keyboards.AdminPanelKeyboard.buttons()
                return
            
            panel_class: Optional[Type[KeyboardTextBase | KeyboardCallbackBase]] = panel_info.get("class")
            message: str = panel_info.get("text", message)
            
            if panel_class == admin_panel_keyboards.ChannelManagementKeyboard:
                channels = await channel_service.get_all_channels()
                channels = [channel async for channel in channels]
                buttons = panel_class.buttons(channels=channels)
            else:
                buttons = panel_class.buttons() if panel_class else buttons
                    
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in admin dashboard.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = admin_panel_keyboards.AdminPanelKeyboard.buttons()
        finally:
            
            if message:
            
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons
                )
                raise events.StopPropagation  
