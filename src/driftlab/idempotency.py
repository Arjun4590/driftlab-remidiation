"""Stable request identities for safely replaying committed operations."""

import hashlib
import json
import re


class IdempotencyConflict(ValueError):
    pass


def validate_key(value):
    if value is not None and not re.fullmatch(r"[A-Za-z0-9_.:-]{8,128}", value):
        raise ValueError(
            "Idempotency-Key must contain 8–128 letters, digits, dots, colons, underscores or hyphens"
        )
    return value


def request_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()
