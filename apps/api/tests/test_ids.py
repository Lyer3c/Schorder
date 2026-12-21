"""Identifier policy tests."""

import re

from schorder.platform.ids import new_request_id, new_uuid4


def test_public_ids_are_random_uuid4() -> None:
    first = new_uuid4()
    second = new_uuid4()

    assert first.version == 4
    assert second.version == 4
    assert first != second


def test_request_ids_are_opaque_and_prefixed() -> None:
    request_id = new_request_id()

    assert re.fullmatch(r"req_[0-9a-f]{32}", request_id)
