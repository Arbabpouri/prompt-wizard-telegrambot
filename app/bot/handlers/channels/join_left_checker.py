from telethon import events
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.services.channel_service import channel_service
from app.services.channel_membership_service import channel_membership_service
from app.bot.keyboards.user_panel import ChannelMembership
from app.infrastructure.logging.logger import get_logger


logger = get_logger(__file__)


async def join_left_check(event: events.ChatAction.Event):
    try:
        user_id = event.user_id
        chat_id = str(event.chat_id)
        chat_id = int(chat_id.replace('-100', "", 1)) if chat_id.startswith('-100') else int(chat_id)
        
        channel_exist = await channel_service.get_channel(telegram_channel_id=chat_id)
        if not channel_exist:
            return

        if event.user_left or event.user_kicked:
            try:
                await channel_membership_service.user_remove_membership(user_id=user_id)

                buttons = ChannelMembership.buttons(channels=[channel_exist])
                async with async_translate(user_id=user_id):
                    await bot.send_message(
                        entity=user_id,
                        message=_("⚠ You have left the %(channel_name)s. Your access has been revoked." % {'channel_name': channel_exist.channel_name}),
                        buttons=buttons
                    )
            
            except Exception as e:
                logger.error('Error in channel membership check, send channel:', exc_info=e)

    except Exception as e:
        logger.error("Error in channel membership check.", exc_info=e)
    finally:
        raise events.StopPropagation
