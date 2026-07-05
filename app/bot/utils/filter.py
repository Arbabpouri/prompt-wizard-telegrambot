import asyncio
import nest_asyncio
from telethon import events
from pydantic import BaseModel
from typing import Optional, Callable, Tuple, List, Union
from app.services.user_service import user_service
from app.core.i18n import async_translate, _

nest_asyncio.apply()

def set_filter(
    event,
    is_private: Optional[bool] = True,
    is_group: Optional[bool] = False,
    is_channel: Optional[bool] = False,
    is_admin: Optional[bool] = None,
    is_banned: Optional[bool] = False,
    buttons_texts: Optional[Union[List[str], str]] = None,
    in_states: Optional[Union[List[int], int]] = None,
    data_parsers: Optional[Union[List[Callable], Callable]] = None,
    actions: Optional[Union[List[str], str]] = None,
) -> bool:

    async def async_inner(
        local_buttons_texts=buttons_texts,
        local_in_states=in_states,
        local_data_parsers=data_parsers,
        local_actions=actions
    ):

        if isinstance(event, (events.CallbackQuery.Event, events.NewMessage.Event)):
            user_id = event.sender_id
        elif isinstance(event, events.ChatAction.Event):
            user_id = event.user_id
        else:
            return False
        
        if is_private is not None and event.is_private is not is_private:
            return False
        if is_group is not None and event.is_group is not is_group:
            return False
        if is_channel is not None and event.is_channel is not is_channel:
            return False
        if is_admin is not None and is_admin is not await user_service.is_admin(telegram_user_id=user_id):
            return False
        if is_banned is not None and is_banned is not await user_service.is_banned(telegram_user_id=user_id):
            return False

        if local_buttons_texts is not None:
            if not isinstance(event, events.NewMessage.Event):
                return False

            text: str = str(event.message.message)
            if not text:
                return False

            if isinstance(local_buttons_texts, str):
                local_buttons_texts = [local_buttons_texts]

            async with async_translate(user_id=user_id):
                translated_buttons_texts = [_(btn) for btn in local_buttons_texts]

            if text not in translated_buttons_texts:
                return False

        if local_in_states is not None:
            if isinstance(local_in_states, int):
                local_in_states = [local_in_states]

            state = await user_service.get_user_cache(telegram_user_id=user_id)
            if not state or state.state not in local_in_states:
                return False

        if local_data_parsers is not None:
            if not isinstance(event, events.CallbackQuery.Event):
                return False

            if callable(local_data_parsers):
                local_data_parsers = [local_data_parsers]
            if isinstance(local_actions, str):
                local_actions = [local_actions]

            for parser in local_data_parsers:
                parsed: Tuple[str, Optional[BaseModel]] | None = parser(event.data)
                if not parsed:
                    continue
                action, payloads = parsed
                if local_actions is not None and action not in local_actions:
                    continue
                break
            else:
                return False

        return True

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(async_inner())
