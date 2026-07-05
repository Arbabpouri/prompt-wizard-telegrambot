from typing import Optional
from telethon import events
from telethon import types
from telethon import functions
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import ChannelManagementKeyboard, BackToChannelManagementKeyboard, AdminPanelKeyboard
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.core.states import States
from app.constants.text_common import Messages

logger = get_logger(__file__)


async def add_channel(event: events.CallbackQuery.Event) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = _("⚠ Please first make the bot a channel admin, then forward a message from the channel to the bot.")
            buttons = BackToChannelManagementKeyboard.buttons()
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            await event.delete()
            
            await user_service.set_user_cache(
                telegram_user_id=event.sender_id,
                state=States.ADD_CHANNEL.value,
            )

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in balance update.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = ChannelManagementKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons
                )
                raise events.StopPropagation


async def add_channel_get_channel(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToChannelManagementKeyboard.buttons()
            
            if (
                event.forward and 
                (chat := await event.forward.get_chat()) and 
                isinstance(chat, types.Channel) and 
                chat.admin_rights
            ):
                
                channel_exist = await channel_service.get_channel(
                    telegram_channel_id=chat.id
                )
                
                if channel_exist:
                    message = _("⛔ This channel already exis.")
                    return
                
                channel_url: types.messages.ExportedChatInvite = await bot(functions.messages.ExportChatInviteRequest(peer=chat))
                
                channel_url = channel_url.link
                channel = await channel_service.add_channel(
                    telegram_channel_id=chat.id,
                    channel_name=chat.title,
                    channel_url=channel_url
                )
                
                if channel:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    message = _("✅ Channel <code>%(channel_name)s</code> Added Successfully.") % {"channel_name": channel.channel_name}
                    channels = await channel_service.get_all_channels()
                    channels = [channel async for channel in channels]
                    buttons = ChannelManagementKeyboard.buttons(channels=channels)
                    return
                
                message = _("⚠️ Failed to add channel. Please make sure the bot is an admin in the channel and try again.")
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in add channel.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = AdminPanelKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons
                )
                raise events.StopPropagation


async def delete_channel(event: events.CallbackQuery.Event) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = None
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            action, datas = ChannelManagementKeyboard.parse_data(event.data)
            datas: Optional[ChannelManagementKeyboard.Kwargs]

            if not datas or not datas.cid:
                message = _(Messages.INVALID_COMMAND)
                channels = list(await channel_service.get_all_channels())
                buttons = ChannelManagementKeyboard.buttons(channels=channels)
                return
            
            deleted = await channel_service.delete_channel(telegram_channel_id=datas.cid)

            channels = await channel_service.get_all_channels()
            channels = [channel async for channel in channels]
            buttons = ChannelManagementKeyboard.buttons(channels=channels)
            
            message = (
                _("✅ Channel <code>%(channel_id)d</code> Deleted Successfully.") % {"channel_id": datas.cid}
                if deleted
                else 
                _("⚠️ Failed to delete channel <code>%(channel_id)d</code>.") % {"channel_id": datas.cid}
            )
            
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in delete channel.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = AdminPanelKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons
                )
                raise events.StopPropagation
