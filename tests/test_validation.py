#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared request validation tests

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/12/25 00:00
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""

# pylint: disable=unused-import
from pytest import mark

from . import client

PROVIDERS = ["wecom_group_bot", "feishu_group_bot"]


@mark.parametrize("provider", PROVIDERS)
# pylint: disable=redefined-outer-name
def test_missing_text(client, provider):
    """
    Test home POST route without message text
    :param client: TestClient object
    :param provider: Provider name
    :return:
    """
    headers = {"Bot-Key": "test-key"}
    response = client.post("/", query_string={"api": provider}, headers=headers)
    assert (
        response.status_code == 400
        and "Missing required parameter: text" in response.text
    )


@mark.parametrize("provider", PROVIDERS)
# pylint: disable=redefined-outer-name
def test_missing_required_header(client, provider):
    """
    Test home POST route without provider required header
    :param client: TestClient object
    :param provider: Provider name
    :return:
    """
    data = {"api": provider, "text": "This is a test message."}
    headers = {"Wrong-Key": "test-key"}
    response = client.post("/", query_string=data, headers=headers)
    assert (
        response.status_code == 400 and "Missing required header key" in response.text
    )


@mark.parametrize("provider", PROVIDERS)
# pylint: disable=redefined-outer-name
def test_empty_required_header(client, provider):
    """
    Test home POST route with empty provider required header
    :param client: TestClient object
    :param provider: Provider name
    :return:
    """
    data = {"api": provider, "text": "This is a test message."}
    headers = {"Bot-Key": ""}
    response = client.post("/", query_string=data, headers=headers)
    assert (
        response.status_code == 400 and "Missing required header key" in response.text
    )


@mark.parametrize("provider", PROVIDERS)
# pylint: disable=redefined-outer-name
def test_non_object_json_body(client, provider):
    """
    Test home POST route with a JSON array body
    :param client: TestClient object
    :param provider: Provider name
    :return:
    """
    headers = {"Bot-Key": "test-key"}
    response = client.post("/", json=[provider], headers=headers)
    assert response.status_code == 400
    assert "Must provide a provider name" in response.text
