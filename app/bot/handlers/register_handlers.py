from telethon import events
from app.bot.utils.filter import set_filter
from app.infrastructure.telegram.bot_client import bot
from app.bot.handlers.middleware import user_check
from app.bot.handlers.others import back as back_handlers
from app.bot.handlers.admin import dashboard as admin_dashboard
from app.bot.keyboards import admin_panel as admin_panel_keyboards
from app.bot.handlers.client import dashboard as user_dashboard
from app.bot.handlers.admin import (
    admin_management,
    user_management,
    broadcast_message_panel,
    channel_management,
    settings_management,
    bot_stats
)
from app.bot.handlers.admin import prompt_manager
from app.bot.handlers.channels import join_left_checker
from app.bot.handlers.client.get_prompt import get_prompt
from app.bot.keyboards.commands import Commands
from app.core.states import States
from app.constants.text_common import ButtonsTexts

def register_all_handlers() -> None:
    
    # region middleware handler

    bot.add_event_handler(
        callback=user_check.ensure_user_in_db, 
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(event=e)
        ),
    )

    bot.add_event_handler(
        callback=user_check.ensure_user_in_db, 
        event=events.CallbackQuery(func=lambda e: set_filter(event=e))
    )
    
    # endregion
    
    # region back or cancel handlers
    
    bot.add_event_handler(
        callback=back_handlers.admin_back_handlers, 
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=[
                    ButtonsTexts.BACK_TO_ADMIN_PANEL,
                    admin_panel_keyboards.BackToAdminManagementKeyboard.Texts.BACK_TO_ADMIN_MANAGEMENT,
                    admin_panel_keyboards.BackToBroadcastPanelKeyboard.Texts.BACK_TO_BROADCAST_PANEL,
                    admin_panel_keyboards.BackToChannelManagementKeyboard.Texts.BACK_TO_CHANNEL_MANAGEMENT,
                    admin_panel_keyboards.BackToUserManagementKeyboard.Texts.BACK_TO_USER_MANAGEMENT,
                    admin_panel_keyboards.BackToPromptManagmentKeyboard.Texts.BACK_TO_PROMPT_MANAGEMENT,
                ]
            )
        ),
    )
    
    # endregion

    # region channel chat action (join/left)
    
    bot.add_event_handler(
        callback=join_left_checker.join_left_check, 
        event=events.ChatAction(
            func=lambda e: set_filter(
                event=e,
                is_private=False,
                is_group=False,
                is_channel=True,
            )
        ),
    )
    
    # endregion

    # region admin handlers
    
    bot.add_event_handler(
        callback=bot_stats.bot_stats, 
        event=events.NewMessage(
            incoming=True, 
            func=lambda e: set_filter(
                event=e, 
                is_admin=True,
                buttons_texts=[
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.BOT_STATS,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=admin_dashboard.admin_dashboard, 
        event=events.NewMessage(
            incoming=True, 
            func=lambda e: set_filter(
                event=e, 
                is_admin=True,
                buttons_texts=[
                    admin_dashboard.Commands.CMD_ADMIN,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.ADMIN_MANAGEMENT,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.USER_MANAGEMENT,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.BROADCAST_MESSAGE_PANEL,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.CHANNEL_MANAGEMENT,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.SETTINGS_MANAGEMENT,
                    admin_panel_keyboards.AdminPanelKeyboard.Texts.PROMPT_MANAGMENT,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=admin_management.admin_management,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=[
                    admin_management.AdminManagementKeyboard.Texts.VIEW,
                    admin_management.AdminManagementKeyboard.Texts.ADD,
                    admin_management.AdminManagementKeyboard.Texts.REMOVE,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=admin_management.add_del_admin,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.ADD_ADMIN.value,
                    States.REMOVE_ADMIN.value
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=user_management.user_management,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e, 
                is_admin=True,
                buttons_texts=[
                    admin_panel_keyboards.UserManagementKeyboard.Texts.SEARCH,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.BAN,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.UNBAN,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.INCREASE_BALANCE,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.DECREASE_BALANCE,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.GIVE_BALANCE_TO_ALL,
                    admin_panel_keyboards.UserManagementKeyboard.Texts.TAKE_BALANCE_FROM_ALL,
                ]
            )
        )
    )

    bot.add_event_handler(
        callback=user_management.user_mgmt_get_user_id,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SEARCH_USER.value,
                    States.BAN_USER.value,
                    States.UNBAN_USER.value,
                    States.INCREASE_USER_BALANCE_GET_USER.value,
                    States.DECREASE_USER_BALANCE_GET_USER.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=user_management.balance_update,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.INCREASE_USER_BALANCE_GET_AMOUNT.value,
                    States.DECREASE_USER_BALANCE_GET_AMOUNT.value,
                    States.GIVE_BALANCE_TO_ALL.value,
                    States.TAKE_BALANCE_FROM_ALL.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=broadcast_message_panel.broadcast_message_panel_handler,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=[
                    broadcast_message_panel.BroadcastMessagePanelKeyboard.Texts.SEND_TO_USER,
                    broadcast_message_panel.BroadcastMessagePanelKeyboard.Texts.FORWARD_TO_USER,
                    broadcast_message_panel.BroadcastMessagePanelKeyboard.Texts.SEND_TO_USERS,
                    broadcast_message_panel.BroadcastMessagePanelKeyboard.Texts.FORWARD_TO_USERS,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=broadcast_message_panel.get_user_id_for_broadcast_message,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SEND_MESSAGE_GET_USER_ID.value,
                    States.FORWARD_MESSAGE_GET_USER_ID.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=broadcast_message_panel.get_message_for_broadcast_message,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SEND_MESSAGE_GET_MESSAGE.value,
                    States.FORWARD_MESSAGE_GET_MESSAGE.value,
                    States.SEND_TO_ALL_GET_MESSAGE.value,
                    States.FORWARD_TO_ALL_GET_MESSAGE.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=channel_management.add_channel,
        event=events.CallbackQuery(
            func=lambda e: set_filter(
                e,
                is_admin=True,
                data_parsers=admin_panel_keyboards.ChannelManagementKeyboard.parse_data,
                actions=admin_panel_keyboards.ChannelManagementKeyboard.Actions.ADD
            )
        )
    )
    
    bot.add_event_handler(
        callback=channel_management.add_channel_get_channel,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=States.ADD_CHANNEL.value,
            )
        )
    )
    
    bot.add_event_handler(
        callback=channel_management.delete_channel,
        event=events.CallbackQuery(
            func=lambda e: set_filter(
                e,
                is_admin=True,
                data_parsers=admin_panel_keyboards.ChannelManagementKeyboard.parse_data,
                actions=admin_panel_keyboards.ChannelManagementKeyboard.Actions.REMOVE
            )
        )
    )
    
    bot.add_event_handler(
        callback=settings_management.settings_management,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=[
                    admin_panel_keyboards.SettingsManagementKeyboard.Texts.CHANGE_START_BONUS,
                    admin_panel_keyboards.SettingsManagementKeyboard.Texts.CHANGE_REFERRAL_BONUS,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=settings_management.get_settings_management,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.CHANGE_START_BONUS.value,
                    States.CHANGE_REFERRAL_BONUS.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.add_new_prompt,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=admin_panel_keyboards.PromptManagmentKeyboard.Texts.ADD
            )
        )
    )
    bot.add_event_handler(
        callback=prompt_manager.add_new_prompt_get_image,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.ADD_NEW_PROMPT_GET_IMAGE.value,
                ]
            )
        )
    )
    bot.add_event_handler(
        callback=prompt_manager.add_new_prompt_get_title,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.ADD_NEW_PROMPT_GET_TITLE.value,
                ]
            )
        )
    )
    bot.add_event_handler(
        callback=prompt_manager.add_new_prompt_get_name,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.ADD_NEW_PROMPT_GET_PROMPT_NAME.value,
                ]
            )
        )
    )
    bot.add_event_handler(
        callback=prompt_manager.add_new_prompt_get_text,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.ADD_NEW_PROMPT_GET_PROMPT_TEXT.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.show_all_prompts,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=admin_panel_keyboards.PromptManagmentKeyboard.Texts.SHOW_ALL,
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.show_all_prompts_get_uid,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SHOW_ALL_PROMPTS_GET_UID.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.show_single_prompt,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=admin_panel_keyboards.PromptManagmentKeyboard.Texts.SHOW_SINGLE,
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.show_single_prompt_get_uid,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SHOW_SINGLE_PROMPT_GET_UID.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.delete_prompt,
        event=events.CallbackQuery(
            func=lambda e: set_filter(
                e,
                is_admin=True,
                data_parsers=admin_panel_keyboards.RemovePromptKeyboard.parse_data,
                actions=admin_panel_keyboards.RemovePromptKeyboard.Actions.REMOVE
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.send_prompt_to_channel,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                buttons_texts=admin_panel_keyboards.PromptManagmentKeyboard.Texts.SEND_PROMPT_TO_CHANNEL,
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.send_prompt_to_channel_get_prompt,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SEND_PROMPT_TO_CHANNEL_GET_PROMPT.value,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=prompt_manager.send_prompt_to_channel_get_channel,
        event=events.NewMessage(
            incoming=True,
            func=lambda e: set_filter(
                e,
                is_admin=True,
                in_states=[
                    States.SEND_PROMPT_TO_CHANNEL_GET_CHANNEL.value,
                ]
            )
        )
    )
    
    # endregion

    # region user handlers
    
    bot.add_event_handler(
        callback=user_dashboard.user_dashboard, 
        event=events.NewMessage(
            incoming=True, 
            func=lambda e: set_filter(
                e,
                buttons_texts=[
                    Commands.CMD_START,
                ]
            )
        )
    )
    
    bot.add_event_handler(
        callback=get_prompt, 
        event=events.NewMessage(
            incoming=True, 
            func=lambda e: set_filter(
                e,
            )
        )
    )

    # endregion
    