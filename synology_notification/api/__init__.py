#!/usr/bin/env python3
"""
API providers module

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/24 17:04
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

from ._abstract import AbstractServiceProvider as AbstractServiceProvider
from .feishu import FeishuGroupBotSender as FeishuGroupBotSender
from .wecom import WecomGroupBotSender as WecomGroupBotSender

__all__ = [
    "AbstractServiceProvider",
    "FeishuGroupBotSender",
    "WecomGroupBotSender",
]
