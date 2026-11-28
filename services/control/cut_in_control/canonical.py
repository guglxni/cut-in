"""Canonical bytes for the restricted JSON used in replay identity records."""

import hashlib
import json
import re


MAX_SAFE_INTEGER = 9_007_199_254_740_991
ASCII_KEY = re.compile(r"[A-Za-z0-9._:-]+")


def _validate(value: object) -> None:
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, str):
        value.encode("utf-8")
        return
    if isinstance(value, int) and abs(value) <= MAX_SAFE_INTEGER:
        return
    if isinstance(value, list):
        for item in value:
            _validate(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str) or not ASCII_KEY.fullmatch(key):
                raise ValueError("Canonical JSON keys must be nonempty ASCII identifiers")
            _validate(item)
        return
    raise ValueError("Canonical JSON accepts scalars, lists and objects with safe integer numbers")


def canonical_json(value: object) -> bytes:
    _validate(value)
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def canonical_digest(value: object) -> str:
    return f"sha256:{hashlib.sha256(canonical_json(value)).hexdigest()}"
