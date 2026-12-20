"""Validation of phone numbers and CDR rows."""
from __future__ import annotations

import re
from dataclasses import dataclass

# Pakistani mobile numbers: 03XXXXXXXXX or +923XXXXXXXXX / 923XXXXXXXXX
_PK_MOBILE = re.compile(r"^(?:\+?92|0)3\d{9}$")


class ValidationError(ValueError):
    pass


def normalize_number(raw: str) -> str:
    """Return the number in canonical 03XXXXXXXXX form or raise ValidationError."""
    cleaned = re.sub(r"[\s\-()]", "", str(raw))
    if not _PK_MOBILE.match(cleaned):
        raise ValidationError(f"invalid mobile number: {raw!r}")
    digits = cleaned.lstrip("+")
    if digits.startswith("92"):
        digits = "0" + digits[2:]
    return digits


@dataclass(frozen=True)
class CallRecord:
    caller: str
    receiver: str
    duration: int
    started_at: str | None = None
    tower_id: str | None = None

    @classmethod
    def from_row(cls, row: dict) -> CallRecord:
        caller = normalize_number(row["caller"])
        receiver = normalize_number(row["receiver"])
        if caller == receiver:
            raise ValidationError("caller and receiver are the same number")
        try:
            duration = int(row["duration"])
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"bad duration: {row.get('duration')!r}") from exc
        if duration < 0:
            raise ValidationError("duration must be >= 0")
        started = row.get("started_at") or None
        tower = row.get("tower_id") or None
        return cls(caller, receiver, duration, started, tower)
