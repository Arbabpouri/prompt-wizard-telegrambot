from typing import Dict, Optional, Type
from telethon import events
from telethon.custom import Message
from app.constants.text_common import Messages, ButtonsTexts
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.bot.keyboards.commands import Commands
from app.bot.keyboards import admin_panel as admin_panel_keyboards
from app.bot.keyboards.base import KeyboardCallbackBase, KeyboardTextBase
from app.infrastructure.logging.logger import get_logger
from app.services.prompt_service import prompt_service

logger = get_logger(__file__)


async def admin_back_handlers(event: Message):
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = None
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            # Define a mapping of commands to their corresponding panel classes and texts, use _() for translation
            BACKS: Dict[str, Dict[str, str | Type[KeyboardTextBase | KeyboardCallbackBase] | None]] = {
                _(admin_panel_keyboards.BackToAdminManagementKeyboard.Texts.BACK_TO_ADMIN_MANAGEMENT): {
                    "class": admin_panel_keyboards.AdminManagementKeyboard,
                    "text": _(
                        "<b>🔙 Back to Admin Management</b>\n\n"
                        "You are now back in the Admin Management panel. Manage your admins and permissions here."
                    ),
                },
                _(admin_panel_keyboards.BackToBroadcastPanelKeyboard.Texts.BACK_TO_BROADCAST_PANEL): {
                    "class": admin_panel_keyboards.BroadcastMessagePanelKeyboard,
                    "text": _(
                        "<b>📢 Back to Broadcast Panel</b>\n\n"
                        "You are now back in the Broadcast Message panel. Send messages to your users here."
                    ),
                },
                _(admin_panel_keyboards.BackToChannelManagementKeyboard.Texts.BACK_TO_CHANNEL_MANAGEMENT): {
                    "class": admin_panel_keyboards.AdminPanelKeyboard,
                    "text": _(
                        "<b>📺 Back to Channel Management</b>\n\n"
                        "You are now back in the Channel Management panel. Manage your channels and posts here."
                    ),
                },
                _(admin_panel_keyboards.BackToUserManagementKeyboard.Texts.BACK_TO_USER_MANAGEMENT): {
                    "class": admin_panel_keyboards.UserManagementKeyboard,
                    "text": _(
                        "<b>👥 Back to User Management</b>\n\n"
                        "You are now back in the User Management panel. View and manage your users here."
                    ),
                },
                _(admin_panel_keyboards.BackToPromptManagmentKeyboard.Texts.BACK_TO_PROMPT_MANAGEMENT): {
                    "class": admin_panel_keyboards.PromptManagmentKeyboard,
                    "text": _(
                        "<b>🧠 Back to Prompt Management</b>\n\n"
                        "You are now back in the Prompt Management panel. View and manage your users here."
                    ),
                },
                _(ButtonsTexts.BACK_TO_ADMIN_PANEL): {
                    "class": admin_panel_keyboards.AdminPanelKeyboard,
                    "text": _(
                        "<b>👑 Back to Admin Panel</b>\n\n"
                        "You are now back in the Admin panel. View and manage your bot here."
                    )
                },
            }
            
            command = event.message.message
            if panel_info := BACKS.get(command):
                
                if command == _(admin_panel_keyboards.BackToPromptManagmentKeyboard.Texts.BACK_TO_PROMPT_MANAGEMENT):
                    await prompt_service.remove_prompt_cache(event.sender_id)
                
                panel_class: Optional[Type[KeyboardTextBase | KeyboardCallbackBase]] = panel_info.get("class")
                message: Optional[str] = panel_info.get("text", message)
                buttons = panel_class.buttons() if panel_class else buttons
                
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = None
            logger.error("Error in back handlers.", exc_info=e)
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                raise events.StopPropagation  
        

async def user_back_handlers(event: Message):
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = None
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            # Define a mapping of commands to their corresponding panel classes and texts, use _() for translation
            BACKS: Dict[str, Dict[str, str | Type[KeyboardTextBase | KeyboardCallbackBase] | None]] = {
                Commands.CMD_START: {
                    "class": None,
                    "text": _(
                        "<b>🔙 Back to Main Menu</b>\n\n"
                        "You are now back in the main menu."
                    ),
                }
            }
            
            command = event.message.message
            if panel_info := BACKS.get(command):
                
                panel_class: Optional[Type[KeyboardTextBase | KeyboardCallbackBase]] = panel_info.get("class")
                message: Optional[str] = panel_info.get("text", message)
                
                buttons = panel_class.buttons() if panel_class else buttons
                
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = None
            logger.error("Error in back handlers.", exc_info=e)
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                raise events.StopPropagation  
        

