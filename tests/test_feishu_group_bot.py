#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test for Feishu Group Bot

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/12/25 00:00
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

# pylint: disable=unused-import
from base64 import b64encode
from hashlib import sha256
from hmac import new as hmac_new
from unittest.mock import MagicMock, patch

from requests import ConnectionError as RequestsConnectionError
from requests import Timeout as RequestsTimeout

from synology_notification.api import FeishuGroupBotSender as FGBSender

from . import client


# pylint: disable=protected-access,redefined-outer-name
def test_success(client):
    """
    Test home POST route, message type should be text
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    response_mock = MagicMock()
    response_mock.json.return_value = {"code": 0, "msg": "success"}
    with patch(
        "synology_notification.api.feishu.requests.post", return_value=response_mock
    ) as post:
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 200
    assert response.json == {"code": 0, "msg": "success"}
    assert (
        post.call_args.args[0]
        == "https://open.feishu.cn/open-apis/bot/v2/hook/test-token"
    )
    assert post.call_args.kwargs["json"] == {
        "msg_type": "text",
        "content": {"text": "This is a test message."},
    }


# pylint: disable=protected-access,redefined-outer-name
def test_legacy_success_response(client):
    """
    Test home POST route with Feishu legacy success response
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    response_mock = MagicMock()
    response_mock.json.return_value = {"StatusCode": 0, "StatusMessage": "success"}
    with patch(
        "synology_notification.api.feishu.requests.post", return_value=response_mock
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 200


# pylint: disable=protected-access,redefined-outer-name
def test_signature(client):
    """
    Test home POST route with Feishu bot secret
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {
        FGBSender._Required_Headers_Key: "test-token",
        FGBSender._Optional_Secret_Header_Key: "test-secret",
    }
    response_mock = MagicMock()
    response_mock.json.return_value = {"code": 0, "msg": "success"}
    with (
        patch(
            "synology_notification.api.feishu.requests.post", return_value=response_mock
        ) as post,
        patch("synology_notification.api.feishu.time", return_value=1700000000),
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 200
    payload = post.call_args.kwargs["json"]
    assert payload["timestamp"] == "1700000000"
    string_to_sign = "1700000000\ntest-secret"
    hmac_code = hmac_new(string_to_sign.encode("utf-8"), digestmod=sha256).digest()
    assert payload["sign"] == b64encode(hmac_code).decode("utf-8")


# pylint: disable=protected-access,redefined-outer-name
def test_connection_error(client):
    """
    Test home POST route when Feishu is unreachable
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    with patch(
        "synology_notification.api.feishu.requests.post",
        side_effect=RequestsConnectionError,
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "Feishu notification service unavailable" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_invalid_response(client):
    """
    Test home POST route when Feishu returns invalid JSON
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    response_mock = MagicMock()
    response_mock.json.side_effect = ValueError("Invalid JSON")
    with patch(
        "synology_notification.api.feishu.requests.post", return_value=response_mock
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "returned invalid response" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_rejected_message(client):
    """
    Test home POST route when Feishu rejects the message
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    response_mock = MagicMock()
    response_mock.json.return_value = {"code": 19021, "msg": "sign match fail"}
    with patch(
        "synology_notification.api.feishu.requests.post", return_value=response_mock
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "rejected the message" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_timeout(client):
    """
    Test home POST route when Feishu request times out
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    with patch(
        "synology_notification.api.feishu.requests.post",
        side_effect=RequestsTimeout,
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 504
    assert "Feishu notification service timed out" in response.text


# pylint: disable=protected-access,redefined-outer-name
def test_unexpected_response(client):
    """
    Test home POST route when Feishu returns a non-object response
    :param client: TestClient object
    :return:
    """
    data = {
        "api": "feishu_group_bot",
        "text": "This is a test message.",
    }
    headers = {FGBSender._Required_Headers_Key: "test-token"}
    response_mock = MagicMock()
    response_mock.json.return_value = ["unexpected"]
    with patch(
        "synology_notification.api.feishu.requests.post", return_value=response_mock
    ):
        response = client.post("/", query_string=data, headers=headers)
    assert response.status_code == 502
    assert "returned invalid response" in response.text
