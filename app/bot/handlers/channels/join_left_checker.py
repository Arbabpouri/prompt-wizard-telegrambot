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
        
        check_membership = await channel_membership_service.get_membership(
            telegram_user_id=user_id, 
            telegram_channel_id=chat_id,
        )
        if (event.user_joined or event.user_added) and not check_membership:
            await channel_membership_service.add_membership(telegram_user_id=user_id, telegram_channel_id=chat_id)
        elif (event.user_left or event.user_kicked) and check_membership:
            await channel_membership_service.remove_membership(telegram_user_id=user_id, telegram_channel_id=chat_id)
            try:
                channels = await channel_service.get_all_channels()
                channels = [channel async for channel in channels]
                channel_ids = [channel.telegram_channel_id for channel in channels]

                check_memberships = await channel_membership_service.check_memberships(
                    telegram_user_id=user_id, 
                    telegram_channel_ids=channel_ids,
                )
                
                channels_must_be_joined = []
                
                if not check_membership:
                    channels_must_be_joined = channels
                
                else:
                    channels_not_joined_ids = set(channel_ids) - set(check_memberships)
                    if channels_not_joined_ids:
                        for channel in channels:
                            if channel.telegram_channel_id in channels_not_joined_ids:
                                channels_must_be_joined.append(channel)

                buttons = ChannelMembership.buttons(channels=channels_must_be_joined)
                async with async_translate(user_id=user_id):
                    await bot.send_message(
                        entity=user_id,
                        message=_("⚠ You have left the channel. Your access has been revoked."),
                        buttons=buttons
                    )
            
            except:
                pass

    except Exception as e:
        logger.error("Error in channel membership check.", exc_info=e)
    finally:
        raise events.StopPropagation
