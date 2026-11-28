"""Shared public cursor projection for replay and optional fixture events."""

from typing import TypedDict


class EventRef(TypedDict):
    cursor: int
    kind: str
    ref: str
    digest: str


def check_page(after: int, limit: int) -> None:
    if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("invalid_page")
