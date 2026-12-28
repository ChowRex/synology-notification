#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests module

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/6/26 09:40
- Copyright: Copyright © 2025 Rex Zhou. All rights reserved.
"""
from pytest import fixture

from synology_notification import app


@fixture
def client():
    """
    Create a Flask test client
    :return:
    """
    app.config["TESTING"] = True

    # pylint: disable=redefined-outer-name
    with app.test_client() as test_client:
        with app.app_context():
            yield test_client
