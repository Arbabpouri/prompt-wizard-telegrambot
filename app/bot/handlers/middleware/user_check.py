from typing import Optional
from telethon import types
from telethon import errors
from telethon import events
from telethon import functions
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.services.user_service import user_service
from app.services.channel_service import channel_service
from app.services.channel_membership_service import channel_membership_service
from app.services.settings_service import settings_service
from app.core.i18n import async_translate, _
from app.bot.keyboards.user_panel import ChannelMembership
from app.bot.keyboards.commands import Commands
from app.schemas.user import UserModelDomain
from app.constants.text_common import Messages


async def ensure_user_in_db(event: Message | events.CallbackQuery.Event) -> None:
    
    referred_by: Optional[str] = None
    inviter: Optional[UserModelDomain] = None
    user_exist = await user_service.get_user(telegram_user_id=event.sender_id)
    
    if not user_exist:
        
        if isinstance(event, events.NewMessage) and (text := str(event.message.message)) and text.startswith(Commands.CMD_START):
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            referral_code = text.strip().replace(Commands.CMD_START, "").strip()
            inviter: UserModelDomain = await user_service.get_user_with_referral_code(referral_code=referral_code)
            if inviter:
                referred_by = referral_code
        
        user_exist = await user_service.add_user(
            telegram_user_id=event.sender_id,
            referred_by=referred_by,
            referral_reward_given=False if referred_by else None
        )
    
    channel_to_subscribe = []

    check_membership = await channel_membership_service.get_membership(user_id=event.sender_id)
    
    if user_exist.is_admin is False and (not check_membership or not check_membership.is_joined):

        if check_membership:
            await channel_membership_service.user_remove_membership(user_id=event.sender_id)
        
        channels = await channel_service.get_all_channels()
        channels = [channel async for channel in channels]
    
        for channel in channels:
            try:
                await bot(
                    functions.channels.GetParticipantRequest(
                        channel=types.PeerChannel(channel.telegram_channel_id),
                        participant=types.PeerUser(event.sender_id),
                    )
                )
            except errors.UserNotParticipantError:
                channel_to_subscribe.append(channel)
            except (errors.ChatAdminRequiredError, errors.ChannelPrivateError):
                await channel_service.delete_channel(telegram_channel_id=channel.telegram_channel_id)
            except Exception:
                pass

        if channel_to_subscribe:
            async with async_translate(language=user_exist.language):
                buttons = ChannelMembership.buttons(channels=channel_to_subscribe)
                await bot.send_message(
                    entity=event.chat_id,
                    message=_("⚠ To use the robot's services, you must first become a member of the following channels."),
                    buttons=buttons,
                )
            
            raise events.StopPropagation

    elif inviter and referred_by and user_exist.referral_reward_given is False:
        
        update_referral_reward_given = await user_service.update_user(telegram_user_id=event.sender_id, referral_reward_given=True)
        if not update_referral_reward_given:
            return
        
        amount_increase = await settings_service.referral_bonus()
        await user_service.update_user(telegram_user_id=inviter.telegram_user_id, balance=amount_increase)
        
        try:
            async with async_translate(language=user_exist.language):
                message = _(
                    "🎉 <b>Great news!</b>\n"
                    f"💵 Your account balance just got <b>+{amount_increase}</b> 🎯\n"
                    "🤝 Thanks for adding a new referral!"
                )
                await bot.send_message(
                    entity=types.PeerUser(inviter.telegram_user_id),
                    message=message,
                )
        except:
            pass
    
    if isinstance(event, events.CallbackQuery.Event):
        parse = ChannelMembership.parse_data(event.data)
        if parse and parse[0] == ChannelMembership.Actions.CHECK:
            await event.delete()
            if not channel_to_subscribe:
                async with async_translate(language=user_exist.language):
                    await bot.send_message(
                        entity=event.sender_id,
                        message=_(Messages.START_TEXT)
                    )
