import asyncio
from datetime import datetime, timedelta, timezone
from telethon import TelegramClient, types, functions, errors
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.services.channel_membership_service import channel_membership_service
from app.infrastructure.logging.logger import get_logger


logger = get_logger(__name__)


async def membership_checker(ctx) -> None:
    
    
    channels = await channel_service.get_all_channels()
    channels = [channel async for channel in channels]
    
    if not channels:
        return
    
    bot_client: TelegramClient = ctx.get('bot')
    if not bot_client:
        return
    
    to_datetime: datetime = datetime.now(timezone.utc) - timedelta(hours=12)
    async for user in await user_service.get_user_with_last_check_membership_datetime(to_datetime=to_datetime):
        
        for channel in channels:
            try:
                check_participant = await bot_client(
                    functions.channels.GetParticipantRequest(
                        channel=types.PeerChannel(int(channel.telegram_channel_id)),
                        participant=types.PeerUser(user.telegram_user_id),
                    )
                )
                if check_participant:
                    await channel_membership_service.add_membership(
                        telegram_user_id=user.telegram_user_id,
                        telegram_channel_id=channel.telegram_channel_id,
                    )
            
            except errors.UserNotParticipantError:
                await channel_membership_service.remove_membership(
                    telegram_user_id=user.telegram_user_id,
                    telegram_channel_id=channel.telegram_channel_id,
                )
            except (errors.ChatAdminRequiredError, errors.ChannelPrivateError):
                await channel_service.delete_channel(telegram_channel_id=channel.telegram_channel_id)
            except errors.FloodWaitError as e:
                logger.warning(f"FloodWait {e.seconds}s")
                await asyncio.sleep(e.seconds)
            except Exception as e:
                logger.error("Unexpected error in membership_checker.", exc_info=e)
