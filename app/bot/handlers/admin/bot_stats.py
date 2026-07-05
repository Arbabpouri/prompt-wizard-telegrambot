from datetime import datetime, timedelta, timezone
from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import AdminPanelKeyboard
from app.infrastructure.logging.logger import get_logger
from app.services.settings_service import settings_service
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.constants.text_common import Messages


logger = get_logger(__file__)


async def bot_stats(event: Message) -> None:
    
    async with async_translate(user_id=event.sender_id):
        
        try:
            message = None
            buttons = AdminPanelKeyboard.buttons()
            
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            today: datetime = datetime.now(tz=timezone.utc)
            today: datetime = today.replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0
            )
            last_week: datetime = today - timedelta(weeks=1)
            last_month: datetime = today - timedelta(days=30)
            
            users_num = await user_service.get_user_num()
            users_today_num = await user_service.get_user_count_by_datetime(from_datetime=today)
            users_last_week_num = await user_service.get_user_count_by_datetime(from_datetime=last_week)
            users_last_month_num = await user_service.get_user_count_by_datetime(from_datetime=last_month)
            admins_num = await user_service.get_user_num(is_admin=True)
            banned_num = await user_service.get_user_num(is_banned=True)
            channels_num = await channel_service.get_channels_num()
            
            message = _(
                "📊 <b>Dashboard Statistics</b>\n\n"
                
                "👥 <b>Total Users:</b> %(users_num)s\n"
                "📅 <b>Users Today:</b> %(users_today)s\n"
                "📆 <b>Users Last 7 Days:</b> %(users_week)s\n"
                "🗓 <b>Users Last 30 Days:</b> %(users_month)s\n\n"

                "👑 <b>Admins:</b> %(admins)s\n"
                "🚫 <b>Banned Users:</b> %(banned)s\n"
                "📢 <b>Channels:</b> %(channels)s\n"
            ) % {
                "users_num": users_num,
                "users_today": users_today_num,
                "users_week": users_last_week_num,
                "users_month": users_last_month_num,
                "admins": admins_num,
                "banned": banned_num,
                "channels": channels_num,
            }
        
        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error(f"Error in bot stats handler.", exc_info=e)
            message = _(Messages.ERROR_IN_PROCESSING)
        finally:
            
            if message:
                await bot.send_message(
                    entity=event.chat_id,
                    message=message,
                    buttons=buttons,
                )
                
                raise events.StopPropagation
  