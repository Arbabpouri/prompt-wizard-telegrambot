import abc
from pydantic import BaseModel, ValidationError
from typing import Optional, List, Tuple, Dict, Any, final
from telethon import Button
from telethon.types import KeyboardButtonCallback, KeyboardButtonUrl


_CALLBACK_SEP = "|"
_CALLBACK_KV_SEP = ":"


class _KeyboardBase(abc.ABC):

    @classmethod
    @abc.abstractmethod
    def buttons(cls, *args, **kwargs) -> List[List[Button]]:
        raise NotImplementedError


class KeyboardTextBase(_KeyboardBase, abc.ABC):
    
    @final
    @staticmethod
    def text(text: str, resize: Optional[bool] = True, single_use: Optional[bool] = True) -> Button:
        return Button.text(text, resize=resize, single_use=single_use)
    
    def __init_subclass__(cls):
        super().__init_subclass__()
        
        if cls.Texts is KeyboardTextBase.Texts:
            raise TypeError(
                f"{cls.__name__} must define its own Texts class."
            )
 
    class Texts:
        pass


class KeyboardCallbackBase(_KeyboardBase, abc.ABC):
    
    prefix: str = None

    @final
    @classmethod
    def inline(cls, text: str, action: str, kwargs: Optional[BaseModel] = None) -> KeyboardButtonCallback:

        if not cls.prefix:
            raise ValueError(
                f"{cls.__name__} must define 'prefix' to use inline buttons."
            )

        parts = [cls.prefix, action]

        if kwargs and isinstance(kwargs, BaseModel):
            kwargs_dict = kwargs.model_dump()
        
            for k, v in kwargs_dict.items() if kwargs_dict else []:
                parts.append(f"{k}{_CALLBACK_KV_SEP}{v}")

        data = _CALLBACK_SEP.join(parts).encode()

        return Button.inline(text, data=data)

    @final
    @classmethod
    def url(cls, text: str, url: str, style: str | None = None, icon: int | None = None) -> KeyboardButtonUrl:
        return Button.url(text=text, url=url, style=style, icon=icon)

    @final
    @classmethod
    def parse_data(cls, data: bytes) -> Tuple[str, Optional[BaseModel]] | None:
        
        if not cls.prefix:
            return None

        raw = data.decode()
        parts = raw.split(_CALLBACK_SEP)
        
        if len(parts) < 2:
            return None

        if parts[0] != cls.prefix:
            return None

        action = parts[1]
        payload = {}

        for item in parts[2:]:
            k, v = item.split(_CALLBACK_KV_SEP)
            if v.isdigit():
                v = int(v)
            elif v.lower() == 'none':
                v = None
            payload[k] = v

        try:
            payload = cls.Kwargs.model_validate(payload) if payload else None
        except ValidationError:
            return None

        return action, payload
    
    def __init_subclass__(cls):
        super().__init_subclass__()
        
        if not cls.prefix:
            raise TypeError(
                f"{cls.__name__} must define 'prefix'."
            )

        if cls.Actions is KeyboardCallbackBase.Actions:
            raise TypeError(
                f"{cls.__name__} must define Actions class."
            )

    class Actions:
        pass
    
    class Kwargs(BaseModel):
        pass
