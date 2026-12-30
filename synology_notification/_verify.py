#!/usr/bin/env python3
"""
Verify the requests headers module

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/24 17:18
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

__all__ = [
    "SupportedAPIProviders",
    "verify_api_with_required_headers",
]

from collections.abc import Callable
from enum import Enum
from functools import wraps

from flask import abort, current_app, g, request

from ._request import get_request_value, get_required_header
from .api import AbstractServiceProvider, FeishuGroupBotSender, WecomGroupBotSender


# pylint: disable=invalid-name
class SupportedAPIProviders(Enum):
    """Supported API providers"""

    wecom_group_bot = WecomGroupBotSender
    feishu_group_bot = FeishuGroupBotSender

    @classmethod
    def _all_providers(cls) -> dict[str, type[AbstractServiceProvider]]:
        """
        Return dict of supported API providers
        :return:
        """
        providers = {_.name: _.value for _ in cls}
        return providers

    @classmethod
    def get_provider(cls, provider: str | None) -> AbstractServiceProvider:
        """
        Get a specific API provider.
        :param provider: Provider name.
        :return:
        """
        providers = cls._all_providers()
        if not provider:
            msg = "Must provide a provider name"
            abort(400, description=msg)
        provider_name = str(provider)
        if provider_name not in providers:
            msg = f"Unsupported API provider: {provider_name}"
            current_app.logger.warning(msg)
            abort(406, description=msg)
        instance = providers[provider_name]()
        return instance


def verify_api_with_required_headers(function: Callable):
    """
    Decorator to verify api string and required headers
    :param function: Function to decorate
    :return:
    """

    @wraps(function)
    def wrapper(*args, **kwargs):
        """
        Check api string and required headers
        :return:
        """
        if request.method != "POST":
            return function(*args, **kwargs)
        # Check API validation.
        api = get_request_value("api") or ""
        current_app.logger.debug("Specify API: %s", api)
        provider = SupportedAPIProviders.get_provider(api)
        current_app.logger.debug("Converted API provider: %s", provider)
        # Check required header keys
        assert isinstance(provider, AbstractServiceProvider)
        for required in provider.required_header_keys():
            get_required_header(required)
        g.provider = provider
        return function(*args, **kwargs)

    return wrapper
