"""Shared pytest configuration."""

import os
from collections.abc import Sequence

import pytest


def pytest_collection_modifyitems(items: Sequence[pytest.Item]) -> None:
    """Skip service-backed tests unless the caller explicitly enables them."""

    if os.environ.get("RUN_INTEGRATION") == "1":
        return
    skip_marker = pytest.mark.skip(reason="set RUN_INTEGRATION=1 and start PostgreSQL/Redis to run")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_marker)
