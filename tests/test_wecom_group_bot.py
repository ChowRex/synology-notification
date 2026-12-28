#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test for Wecom Group Bot

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/26 22:54
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

# pylint: disable=unused-import
from unittest.mock import patch

from synology_notification.api import WecomGroupBotSender as WGBSender

from . import client

TEST_KEY = "12345678-1234-5678-1234-567812345678"


# pylint: disable=protected-access,redefined-outer-name
def test_wrong_provider(client):
    """
    Test home POST route for wrong provider
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wrong_provider",
        "text": "This is a test message.",
    }
    headers = {
        WGBSender._Required_Headers_Key: TEST_KEY,
        "Content-Type": "application/json",
    }
    response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 406 and "Unsupported API provider" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_none_provider(client):
    """
    Test home POST route for None provider
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "",
        "text": "This is a test message.",
    }
    headers = {
        WGBSender._Required_Headers_Key: TEST_KEY,
        "Content-Type": "application/json",
    }
    response = client.post("/", query_string=data, headers=headers)
    assert (
        response.status_code == 400 and "Must provide a provider name" in response.text
    )


# pylint: disable=protected-access,redefined-outer-name
def test_success(client):
    """
    Test home POST route, message should be sent through TextBot
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wecom_group_bot",
        "text": "This is a test message.",
    }
    assert WGBSender._Required_Headers_Key in WGBSender.required_header_keys()
    headers = {WGBSender._Required_Headers_Key: TEST_KEY}
    with patch(
        "synology_notification.api.wecom.TextBot.send", return_value={"errcode": 0}
    ) as send:
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 200
    send.assert_called_once_with("This is a test message.")


# pylint: disable=protected-access,redefined-outer-name
def test_json_body(client):
    """
    Test home POST route with parameters in JSON body
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wecom_group_bot",
        "text": "This is a test message.",
    }
    headers = {WGBSender._Required_Headers_Key: TEST_KEY}
    with patch(
        "synology_notification.api.wecom.TextBot.send", return_value={"errcode": 0}
    ) as send:
        response = client.post("/", json=data, headers=headers)
    assert response.status_code == 200
    send.assert_called_once_with("This is a test message.")


# pylint: disable=protected-access,redefined-outer-name
def test_invalid_key(client):
    """
    Test home POST route with invalid WeCom bot key
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wecom_group_bot",
        "text": "This is a test message.",
    }
    headers = {WGBSender._Required_Headers_Key: "invalid-key"}
    response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 400
    assert "Invalid WeCom bot key or message" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_connection_error(client):
    """
    Test home POST route when WeCom is unreachable
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wecom_group_bot",
        "text": "This is a test message.",
    }
    headers = {WGBSender._Required_Headers_Key: TEST_KEY}
    with patch(
        "synology_notification.api.wecom.TextBot.send",
        side_effect=ConnectionRefusedError,
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "WeCom notification service unavailable" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_provider_error(client):
    """
    Test home POST route when WeCom rejects the message
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "wecom_group_bot",
        "text": "This is a test message.",
    }
    headers = {WGBSender._Required_Headers_Key: TEST_KEY}
    with patch(
        "synology_notification.api.wecom.TextBot.send",
        side_effect=OSError,
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "WeCom notification service error" in response.text
