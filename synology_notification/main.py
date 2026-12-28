#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main function

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/24 16:52
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""
from pathlib import Path

from flask import Flask, g, request

from ._verify import verify_api_with_required_headers

app = Flask(__name__)


@app.route("/", methods=["POST", "GET"])
@verify_api_with_required_headers
def root():
    """
    Webhook root entrance
    If request use GET method, return the help document.
    If request use POST method, call the send notice method.
    :return:
    """
    if request.method in ("GET", "HEAD"):
        docs = Path(__file__).parent / "html/index.html"
        return docs.read_text(encoding="utf-8")
    provider = g.provider
    result = provider.send()
    return result
