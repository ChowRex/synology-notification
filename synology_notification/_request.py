#!/usr/bin/env python3
"""
HTTP request parameter helpers

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/12/25 00:00
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

__all__ = [
    "get_request_value",
    "get_required_header",
    "get_required_request_value",
]


from flask import abort, request


def get_request_value(name: str) -> str | None:
    """
    Read a parameter from query string, JSON body or form body in that order.
    :param name: Parameter name
    :return: Stripped string value, or None when absent/not a string
    """
    value = request.args.get(name)
    if value is None and request.is_json:
        payload = request.get_json(silent=True)
        if isinstance(payload, dict):
            value = payload.get(name)
    if value is None:
        value = request.form.get(name)
    if not isinstance(value, str):
        return None
    return value.strip()


def get_required_request_value(name: str) -> str:
    """
    Read a required parameter and return HTTP 400 when it is empty
    :param name: Parameter name
    :return: Stripped string value
    """
    value = get_request_value(name)
    if value is None:
        abort(400, description=f"Missing required parameter: {name}")
        raise AssertionError("unreachable")  # pragma: no cover
    return value


def get_required_header(name: str) -> str:
    """
    Read a required header and return HTTP 400 when it is empty
    :param name: Header name
    :return: Stripped header value
    """
    value = request.headers.get(name)
    if value is None or not value.strip():
        abort(400, description=f"Missing required header key: {name}")
    return value.strip()
