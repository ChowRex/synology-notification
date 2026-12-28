#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Feishu API provider

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/12/25 00:00
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""
__all__ = ["FeishuGroupBotSender"]

from base64 import b64encode
from hashlib import sha256
from hmac import new as hmac_new
from time import time
from typing import List
from urllib.parse import quote

import requests
from flask import abort, current_app, request

from .._request import get_required_header, get_required_request_value
from ._abstract import AbstractServiceProvider


class FeishuGroupBotSender(AbstractServiceProvider):
    """Feishu Group Bot notification class"""

    _Required_Headers_Key = "Bot-Key"
    _Optional_Secret_Header_Key = "Bot-Secret"
    _Webhook_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/{}"
    _Timeout = 10

    @classmethod
    def required_header_keys(cls) -> List[str]:
        """
        Feishu Group Bot notification header keys
        :return: keys
        """
        return [cls._Required_Headers_Key]

    @staticmethod
    def _sign(secret: str, timestamp: str) -> str:
        """
        Generate the signature for Feishu bot security verification
        :param secret: Bot secret
        :param timestamp: Unix timestamp in seconds
        :return: Base64 encoded signature
        """
        string_to_sign = f"{timestamp}\n{secret}"
        hmac_code = hmac_new(string_to_sign.encode("utf-8"), digestmod=sha256).digest()
        return b64encode(hmac_code).decode("utf-8")

    def _build_payload(self, text: str) -> dict:
        """
        Build text message payload, with optional signature
        :param text: Message text
        :return: Payload dict
        """
        payload = {
            "msg_type": "text",
            "content": {
                "text": text,
            },
        }
        secret = request.headers.get(self._Optional_Secret_Header_Key, "").strip()
        if secret:
            timestamp = str(int(time()))
            payload["timestamp"] = timestamp
            payload["sign"] = self._sign(secret, timestamp)
        return payload

    def _post(self, key: str, payload: dict) -> dict:
        """
        Send payload to Feishu and decode the response
        :param key: Bot webhook token
        :param payload: Message payload
        :return: Response dict
        """
        url = self._Webhook_URL.format(quote(key, safe=""))
        try:
            response = requests.post(url, json=payload, timeout=self._Timeout)
            response.raise_for_status()
        except requests.Timeout:
            current_app.logger.error("Feishu bot request timed out")
            abort(504, description="Feishu notification service timed out")
        except requests.RequestException as error:
            current_app.logger.error(
                "Feishu bot request failed: %s", type(error).__name__
            )
            abort(502, description="Feishu notification service unavailable")
        try:
            result = response.json()
        except ValueError:
            current_app.logger.error("Feishu bot returned invalid JSON")
            abort(
                502, description="Feishu notification service returned invalid response"
            )
        if not isinstance(result, dict):
            current_app.logger.error("Feishu bot returned unexpected response")
            abort(
                502, description="Feishu notification service returned invalid response"
            )
        return result

    def send(self) -> dict:
        """
        Feishu Group Bot notification send message
        :return: Result dict
        """
        key = get_required_header(self._Required_Headers_Key)
        text = get_required_request_value("text")
        payload = self._build_payload(text)
        result = self._post(key, payload)
        error_code = result.get("code")
        if error_code is None:
            error_code = result.get("StatusCode", 0)
        if error_code not in (0, "0"):
            message = (
                result.get("msg") or result.get("StatusMessage") or "Unknown error"
            )
            current_app.logger.error(
                "Feishu bot rejected message: code=%s, message=%s",
                error_code,
                message,
            )
            abort(502, description="Feishu notification service rejected the message")
        return result
