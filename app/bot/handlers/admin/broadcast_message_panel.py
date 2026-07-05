from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import BroadcastMessagePanelKeyboard, BackToBroadcastPanelKeyboard
from app.core.states import States
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.constants.text_common import Messages
from app.workers.queue import get_queue


logger = get_logger(__file__)


async def broadcast_message_panel_handler(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BroadcastMessagePanelKeyboard.buttons()
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            text: str = str(event.message.message)
                            
            if text in [_(BroadcastMessagePanelKeyboard.Texts.SEND_TO_USER), _(BroadcastMessagePanelKeyboard.Texts.FORWARD_TO_USER)]:
                state = (
                    States.SEND_MESSAGE_GET_USER_ID.value if text == _(BroadcastMessagePanelKeyboard.Texts.SEND_TO_USER)
                    else States.FORWARD_MESSAGE_GET_USER_ID.value
                )
                await user_service.set_user_cache(telegram_user_id=event.sender_id, state=state)
                message = _("✅ Please enter the Telegram ID of the user you want to send message 📨.")
                buttons = BackToBroadcastPanelKeyboard.buttons()
                return
            
            elif text in [_(BroadcastMessagePanelKeyboard.Texts.SEND_TO_USERS), _(BroadcastMessagePanelKeyboard.Texts.FORWARD_TO_USERS)]:
                state = (
                    States.SEND_TO_ALL_GET_MESSAGE.value if text == _(BroadcastMessagePanelKeyboard.Texts.SEND_TO_USERS)
                    else States.FORWARD_TO_ALL_GET_MESSAGE.value
                )
                await user_service.set_user_cache(telegram_user_id=event.sender_id, state=state)
                message = _(Messages.GIVE_ME_YOUR_MESSAGE)
                buttons = BackToBroadcastPanelKeyboard.buttons()
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in broadcast_message_panel_handler: {e}")
            message = _(Messages.ERROR_IN_PROCESSING)
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation

async def get_user_id_for_broadcast_message(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BroadcastMessagePanelKeyboard.buttons()
            
            user_id: str = str(event.message.message)
            
            if not user_id.isdigit():
                message = _(Messages.INVALID_USER_ID)
                return
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)
            
            user_id = int(user_id)
            state = (
                States.SEND_MESSAGE_GET_MESSAGE.value if user_cache.state == States.SEND_MESSAGE_GET_USER_ID.value
                else States.FORWARD_MESSAGE_GET_MESSAGE.value
            )
            await user_service.set_user_cache(telegram_user_id=event.sender_id, state=state, target=user_id)
            message = _(Messages.GIVE_ME_YOUR_MESSAGE)
            return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in broadcast_message_panel_handler: {e}")
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = BroadcastMessagePanelKeyboard.buttons()
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation

async def get_message_for_broadcast_message(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BroadcastMessagePanelKeyboard.buttons()
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)

            is_to_all = user_cache.state in (States.SEND_TO_ALL_GET_MESSAGE, States.FORWARD_TO_ALL_GET_MESSAGE)
            drop_author = user_cache.state in (States.SEND_MESSAGE_GET_MESSAGE, States.SEND_TO_ALL_GET_MESSAGE,)
            queue = await get_queue()
                        
            if is_to_all:
                targets = await user_service.get_all_telegram_user_ids()
                async for target in targets:
                    await queue.enqueue_job(
                        'forward_message_to_user',
                        target,
                        event.chat_id,
                        event.id,
                        drop_author=drop_author
                    )
            else:
                if not isinstance(user_cache.target, int):
                    message = _(Messages.INVALID_COMMAND)
                    buttons = BroadcastMessagePanelKeyboard.buttons()
                    return
                
                await queue.enqueue_job(
                    'forward_message_to_user',
                    user_cache.target,
                    event.chat_id,
                    event.id,
                    drop_author=drop_author
                )
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            message = _("📬 Your message has been queued for sending ... .")
            buttons = BroadcastMessagePanelKeyboard.buttons()

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in broadcast_message_panel_handler: {e}")
            message = _(Messages.ERROR_IN_PROCESSING)
            buttons = BroadcastMessagePanelKeyboard.buttons()
        finally:
            await bot.send_message(
                entity=event.chat_id,
                message=message,
                buttons=buttons,
            )
            
            raise events.StopPropagation
     