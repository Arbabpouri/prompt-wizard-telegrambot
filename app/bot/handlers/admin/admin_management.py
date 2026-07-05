from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import AdminManagementKeyboard, BackToAdminManagementKeyboard, AdminPanelKeyboard
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.core.states import States
from app.constants.text_common import Messages
from app.core.settings import settings

logger = get_logger(__file__)


async def admin_management(event: Message) -> None:
    
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = AdminManagementKeyboard.buttons()
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)                
            text: str = str(event.message.message)

            admin_list = await user_service.get_admins()       
            
            lines: list[str] = []
            i = 1
            
            async for admin in admin_list:
                if admin.telegram_user_id == event.sender_id and text == _(AdminManagementKeyboard.Texts.REMOVE):
                    continue
                lines.append(f"{i}. <code>{admin.telegram_user_id}</code>\n")
                i += 1
            
            if not lines:
                message = _("👤 There are currently no administrators available to display or manage.")
                return
            
            admin_ids_str = _("").join(lines)
                
            if text == _(AdminManagementKeyboard.Texts.VIEW):
                message = _(
                    "📋 <b>Admin Users</b>\n\n"
                    "Here is the list of admins:\n\n"
                    "%(admin_ids)s\n"
                ) % {"admin_ids": admin_ids_str}
                return

            elif text == _(AdminManagementKeyboard.Texts.ADD):
                message = _(
                    "➕ <b>Add a New Admin</b>\n\n"
                    "Please enter the Telegram ID of the user 📝"
                )
                buttons = BackToAdminManagementKeyboard.buttons()
                await user_service.set_user_cache(
                    telegram_user_id=event.sender_id, 
                    state=States.ADD_ADMIN.value
                )
                return

            elif text == _(AdminManagementKeyboard.Texts.REMOVE):
                message = _(
                    "❌ <b>Remove Admins</b>\n\n"
                    "Please select from the following IDs:\n\n"
                    "%(admin_ids)s\n"
                ) % {"admin_ids": admin_ids_str}
                buttons = BackToAdminManagementKeyboard.buttons()
                await user_service.set_user_cache(
                    telegram_user_id=event.sender_id, 
                    state=States.REMOVE_ADMIN.value
                )
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in admin management.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons
                )
                raise events.StopPropagation


async def add_del_admin(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToAdminManagementKeyboard.buttons()

            user_id_str: str = str(event.message.message)

            if not user_id_str.isdigit():
                message = _(Messages.INVALID_USER_ID)
                return
            
            user_id = int(user_id_str)
            existing_user = await user_service.get_user(telegram_user_id=user_id)
            
            if not existing_user:
                message = _(Messages.USER_NOT_EXISTING_WITH_THIS_USER_ID) % {"user_id": user_id}
                return
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)
                
            if user_cache.state == States.ADD_ADMIN.value:
                
                if user_id == event.sender_id:
                    message = _("⚠ You cannot add yourself to management.")
                    return
                
                if existing_user.is_admin:
                    message = _("⚠️ User with ID <b>%(user_id)d</b> is already an administrator.") % {'user_id': user_id}
                    return

                added = await user_service.update_user(
                    telegram_user_id=user_id,
                    is_admin=True
                )
                if added:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    message = _("✅ Admin added successfully! User ID: <b>%(user_id)d</b>") % {'user_id': user_id}
                    buttons = AdminManagementKeyboard.buttons()
                    return

                message = _("❌ Failed to add admin. Please try again.")
                return
        
            elif user_cache.state == States.REMOVE_ADMIN.value:
                
                if user_id == event.sender_id:
                    message = _("⚠ You cannot remove yourself from management.")
                    return

                if isinstance(settings.owner_user_id, int):
                    if settings.owner_user_id == user_id:
                        message = _("❌ You can't remove owner")
                        return
                
                if not existing_user.is_admin:
                    message = _("❌ This user is not an admin.")
                    return
                
                deleted = await user_service.update_user(
                    telegram_user_id=user_id,
                    is_admin=False
                )
                if deleted:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    message = _("✅ Admin removed successfully! User ID: <b>%(user_id)d</b>") % {'user_id': user_id}
                    buttons = AdminManagementKeyboard.buttons()
                    return
                message = _("❌ Failed to remove admin. Please try again.")
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in add or delete admin.", exc_info=e)
            buttons = AdminManagementKeyboard.buttons()
            message = _(Messages.ERROR_IN_PROCESSING)
        finally:
            
            if message:
            
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
            
                raise events.StopPropagation
