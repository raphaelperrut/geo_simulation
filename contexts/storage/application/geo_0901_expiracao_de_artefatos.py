"""Logical retention for preview downloads (GEO-0901)."""

import re
from datetime import datetime, timedelta

DEFAULT_RETENTION_DAYS = 15


def parse_retention_days(value: str | None) -> int:
    if value is None:
        return DEFAULT_RETENTION_DAYS
    match = re.fullmatch(r"0*([1-9][0-9]{0,2})", value)
    if match is None or int(match[1]) > 365:
        raise RuntimeError(
            "GEO_JOB_ARTIFACT_RETENTION_DAYS deve ser um inteiro decimal de 1 a 365."
        )
    return int(match[1])


def is_expired(created_at: datetime, now: datetime, retention_days: int) -> bool:
    return created_at < now - timedelta(days=retention_days)
