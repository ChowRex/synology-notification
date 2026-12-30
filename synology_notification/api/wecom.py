#!/usr/bin/env python3
"""
Wecom API provider

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/25 14:33
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

__all__ = ["WecomGroupBotSender"]


from flask import abort, current_app
from pywgb.bot import TextBot

from .._request import get_required_header, get_required_request_value
from ._abstract import AbstractServiceProvider


class WecomGroupBotSender(AbstractServiceProvider):
    """Wecom GroupBot notification class"""

    _Required_Headers_Key = "Bot-Key"

    @classmethod
    def required_header_keys(cls) -> list[str]:
        """
        Wecom GroupBot notification header keys
        :return: keys
        """
        return [cls._Required_Headers_Key]

    def send(self) -> dict:
        """
        Wecom GroupBot notification send message
        :return: Result dict
        """
        key = get_required_header(self._Required_Headers_Key)
        text = get_required_request_value("text")
        try:
            bot = TextBot(key)
            return bot.send(text)
        except ValueError:
            current_app.logger.warning("Invalid WeCom bot key or message")
            abort(400, description="Invalid WeCom bot key or message")
        except ConnectionError:
            current_app.logger.error("WeCom bot connection failed")
            abort(502, description="WeCom notification service unavailable")
        except OSError:
            current_app.logger.error("WeCom bot rejected the message")
            abort(502, description="WeCom notification service error")
        raise RuntimeError("unreachable")  # pragma: no cover
