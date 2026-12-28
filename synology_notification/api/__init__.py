#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API providers module

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/24 17:04
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

from ._abstract import AbstractServiceProvider
from .feishu import FeishuGroupBotSender
from .wecom import WecomGroupBotSender
