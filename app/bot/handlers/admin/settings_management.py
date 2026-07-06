from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import SettingsManagementKeyboard, BackToSettingsManagementKeyboard
from app.core.states import States
from app.infrastructure.logging.logger import get_logger
from app.services.settings_service import settings_service
from app.services.user_service import user_service
from app.constants.text_common import Messages


logger = get_logger(__file__)


async def settings_management(event: Message) -> None:
    
    async with async_translate(user_id=event.sender_id):
        
        try:
            message = None
            buttons = None
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)

            text: str = str(event.message.message)
            
            CHANGE_SETTINGS_MAP = {
                _(SettingsManagementKeyboard.Texts.CHANGE_START_BONUS): {
                    "state": States.CHANGE_START_BONUS.value,
                    "message": _("💲 Please send the new start bonus amount.")
                },
                _(SettingsManagementKeyboard.Texts.CHANGE_REFERRAL_BONUS): {
                    "state": States.CHANGE_REFERRAL_BONUS.value,
                    "message": _("💲 Please send the new referral bonus amount.")
                },
            }
                
            if setting_info := CHANGE_SETTINGS_MAP.get(text):
                state = setting_info.get("state")
                if not state:
                    message = _(Messages.ERROR_IN_PROCESSING)
                    buttons = SettingsManagementKeyboard.buttons()
                    return
                await user_service.set_user_cache(telegram_user_id=event.sender_id, state=state)
                message: str = setting_info.get("message", message)
                buttons = BackToSettingsManagementKeyboard.buttons()
        
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in settings_management handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = SettingsManagementKeyboard.buttons()
        finally:
            
            if message:
            
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation
            

async def get_settings_management(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToSettingsManagementKeyboard.buttons()
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)
            
            value: str = str(event.message.message)
            
            if not value.isdigit():
                message = _("❌ Please send a valid number.")
                return
                
            value = int(value)
                
            if value < 0:
                message = _("❌ The amount cannot be negative. Please send a valid number.")
                return

            updated = (
                await settings_service.update_settings(start_bonus=value)
                if user_cache.state == States.CHANGE_START_BONUS.value
                else 
                await settings_service.update_settings(referral_bonus=value)
            )
            
            if not updated:
                message = _(Messages.ERROR_IN_PROCESSING)
                return

            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            message = _("✅ Bonus updated successfully.")
            buttons = SettingsManagementKeyboard.buttons()
            return
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in get_settings_management handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = SettingsManagementKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation
