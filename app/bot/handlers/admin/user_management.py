from telethon import events
from telethon.custom import Message
from app.infrastructure.telegram.bot_client import bot
from app.core.i18n import async_translate, _
from app.bot.keyboards.admin_panel import UserManagementKeyboard, AdminPanelKeyboard, BackToUserManagementKeyboard
from app.infrastructure.logging.logger import get_logger
from app.services.user_service import user_service
from app.core.states import States
from app.constants.text_common import Messages
from app.workers.queue import get_queue

logger = get_logger(__file__)


async def user_management(event: Message) -> None:
    
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToUserManagementKeyboard.buttons()

            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            
            text: str = str(event.message.message)
            
            USER_COMMANDS = {
                _(UserManagementKeyboard.Texts.SEARCH): {
                    "state": States.SEARCH_USER.value,
                    "message": _("🔍 Please enter the Telegram ID of the user you want to search for 📝."),
                },
                _(UserManagementKeyboard.Texts.BAN): {
                    "state": States.BAN_USER.value,
                    "message": _("⛔ Please enter the Telegram ID of the user you want to ban 📝."),
                },
                _(UserManagementKeyboard.Texts.UNBAN): {
                    "state": States.UNBAN_USER.value,
                    "message": _("✅ Please enter the Telegram ID of the user you want to unban 📝."),
                },
                _(UserManagementKeyboard.Texts.INCREASE_BALANCE): {
                    "state": States.INCREASE_USER_BALANCE_GET_USER.value,
                    "message": _("💰 Please enter the Telemgram ID to increase the user's balance by 💵."),
                },
                _(UserManagementKeyboard.Texts.DECREASE_BALANCE): {
                    "state": States.DECREASE_USER_BALANCE_GET_USER.value,
                    "message": _("💸 Please enter the Telegram ID to decrease the user's balance by 💵."),
                },
                _(UserManagementKeyboard.Texts.GIVE_BALANCE_TO_ALL): {
                    "state": States.GIVE_BALANCE_TO_ALL.value,
                    "message": _("🎁 Please enter the amount to give to all users 💰."),
                },
                _(UserManagementKeyboard.Texts.TAKE_BALANCE_FROM_ALL): {
                    "state": States.TAKE_BALANCE_FROM_ALL.value,
                    "message": _("⚡ Please enter the amount to take from all users 💸."),
                },
            }

            command = USER_COMMANDS.get(text)
            if command:
                message = command.get("message", message)
                state = command.get("state")
                if state:
                    await user_service.set_user_cache(
                        telegram_user_id=event.sender_id,
                        state=state
                    )

            else:
                message = _(Messages.INVALID_COMMAND)
                buttons = AdminPanelKeyboard.buttons()

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in user managment.", exc_info=e)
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


async def user_mgmt_get_user_id(event: Message) -> None:
    async with async_translate(user_id=event.sender_id):
        try:
            message = None
            buttons = BackToUserManagementKeyboard.buttons()
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)

            user_id: str = str(event.message.message)
            
            if not user_id.isdigit():
                message = _(Messages.INVALID_USER_ID)
                return
            
            user_id = int(user_id)

            existing_user = await user_service.get_user(telegram_user_id=user_id)
            if not existing_user:
                message = _(Messages.USER_NOT_EXISTING_WITH_THIS_USER_ID) % {"user_id": user_id}
                return
            
            state = user_cache.state
                
            if state == States.SEARCH_USER.value:
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                message = _(
                    "🔍 User Information:\n\n"
                    "• User ID: <code>%(user_id)d</code>\n"
                    "• Balance: <b>%(balance)d</b>\n"
                    "• Admin: %(is_admin)s\n"
                    "• Banned: %(is_banned)s"
                ) % {
                    "user_id": user_id,
                    "balance": existing_user.balance,
                    "is_admin": "✅ Yes" if existing_user.is_admin else "❌ No",
                    "is_banned": "⚠️ Yes" if existing_user.is_banned else "✅ No",
                }
                buttons = UserManagementKeyboard.buttons()
                return

            elif state == States.BAN_USER.value:
                if user_id == event.sender_id:
                    message = _("⚠ You can't ban your self.")
                    return
                
                banned = await user_service.update_user(telegram_user_id=user_id, is_banned=True)
                if banned:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    message = _("⛔ User with ID <b>%(user_id)d</b> has been banned.") % {"user_id": user_id}
                    buttons = UserManagementKeyboard.buttons()
                    return
                message = _("❌ Failed to ban user with ID <b>%(user_id)d</b>.") % {"user_id": user_id}
                return

            elif state == States.UNBAN_USER.value:
                if user_id == event.sender_id:
                    message = _("⚠ You can't unban your self.")
                    return
                unbanned = await user_service.update_user(telegram_user_id=user_id, is_banned=False)
                if unbanned:
                    await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                    message = _("✅ User with ID <b>%(user_id)d</b> has been unbanned.") % {"user_id": user_id}
                    buttons = UserManagementKeyboard.buttons()
                    return
                message = _("❌ Failed to unban user with ID <b>%(user_id)d</b>.") % {"user_id": user_id}
                return

            elif state == States.INCREASE_USER_BALANCE_GET_USER.value:
                await user_service.set_user_cache(
                    telegram_user_id=event.sender_id, 
                    state=States.INCREASE_USER_BALANCE_GET_AMOUNT.value,
                    target=user_id,
                )
                message = _("💰 Please enter the amount to increase balance for user ID <b>%(user_id)d</b>.") % {"user_id": user_id}
                return

            elif state == States.DECREASE_USER_BALANCE_GET_USER.value:
                await user_service.set_user_cache(
                    telegram_user_id=event.sender_id, 
                    state=States.DECREASE_USER_BALANCE_GET_AMOUNT.value,
                    target=user_id
                )
                message = _("💸 Please enter the amount to decrease balance for user ID <b>%(user_id)d</b>.") % {"user_id": user_id}
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in user manegment get user id.", exc_info=e)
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


async def balance_update(event: Message) -> None:
    
    async with async_translate(user_id=event.sender_id):
        try:
            
            message = None
            buttons = BackToUserManagementKeyboard.buttons()
            
            amount: str = str(event.message.message)
            
            if not amount.isdigit():
                message = _("❌ Amount must be number 💰.")
                return
            
            amount: int = int(amount)
            
            user_cache = await user_service.get_user_cache(telegram_user_id=event.sender_id)
            
            if user_cache.state in (States.INCREASE_USER_BALANCE_GET_AMOUNT.value, States.DECREASE_USER_BALANCE_GET_AMOUNT.value,) and user_cache.target:

                user = await user_service.get_user(
                    telegram_user_id=int(user_cache.target)
                )

                is_increase = user_cache.state == States.INCREASE_USER_BALANCE_GET_AMOUNT.value
                new_balance = user.balance + amount if is_increase else user.balance - amount

                update_balance = await user_service.update_user(
                    telegram_user_id=user_cache.target,
                    balance=new_balance,
                )

                if not update_balance:
                    message = _("❌ Failed to update user balance. Please try again.")
                    return

                await user_service.delete_user_cache(
                    telegram_user_id=event.sender_id
                )
                
                action = _(Messages.INCREASED) if is_increase else _(Messages.DECREASED)

                message = _(
                    "✅ Balance %(action)s successfully.\n\n"
                    "👤 User ID: <code>%(user_id)s</code>\n"
                    "💰 Amount: %(amount)s\n"
                    "📊 New Balance: %(balance)s"
                ) % {
                    "action": action,
                    "user_id": user_cache.target,
                    "amount": amount,
                    "balance": update_balance.balance,
                }

                buttons = UserManagementKeyboard.buttons()

                try:
                    notif_message = _(
                        "💳 Your balance has been %(action)s.\n\n"
                        "💰 Amount: %(amount)s\n"
                        "📊 Current Balance: %(balance)s"
                    ) % {
                        "action": action,
                        "amount": amount,
                        "balance": update_balance.balance,
                    }
                    
                    queue = await get_queue()
                    await queue.enqueue_job('send_message_to_user', user_cache.target, notif_message)

                except Exception:
                    logger.warning(
                        f"Can't send notif message to user_id: {user_cache.target}."
                    )

                return

            elif user_cache.state in (States.GIVE_BALANCE_TO_ALL.value, States.TAKE_BALANCE_FROM_ALL.value,):
                
                is_increase = user_cache.state == States.GIVE_BALANCE_TO_ALL.value
                new_balance = amount if is_increase else -amount
                
                update_balance = await user_service.update_users_balance(amount=new_balance)
                if not update_balance:
                    message = _("❌ Failed to update balance for all users. Please try again.")
                    return
                
                await user_service.delete_user_cache(telegram_user_id=event.sender_id)
                
                action = _(Messages.INCREASED) if is_increase else _(Messages.DECREASED)
                message = _(
                    "💳 Your balance has been %(action)s.\n\n"
                    "💰 Amount: %(amount)s\n"
                    "📊 Current Balance: %(balance)s"
                )
                queue = await get_queue()
                
                async for user in update_balance:
                    try:
                        
                        notif_message =  message % {
                            "action": action,
                            "amount": amount,
                            "balance": user.balance,
                        }

                        await queue.enqueue_job('send_message_to_user', user.telegram_user_id, notif_message)

                    except Exception:
                        logger.warning(
                            f"Can't send (increase/ decrease) notif message to user_id: {user.telegram_user_id}."
                        )
                
                message = _("✅ Balance for all users has been %(action)s with %(amount)s .\n\n") % {"action": action, "amount": amount}
                buttons = UserManagementKeyboard.buttons()
                return

        except Exception as e:
            await user_service.delete_user_cache(telegram_user_id=event.sender_id)
            logger.error("Error in balance update.", exc_info=e)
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
