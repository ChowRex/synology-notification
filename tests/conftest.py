#!/usr/bin/env python3
"""
Pytest configuration and fixtures

- Author: Rex Zhou <879582094@qq.com>
- Created Time: 2025/12/30 14:30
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
    with app.test_client() as test_client, app.app_context():
        yield test_client
