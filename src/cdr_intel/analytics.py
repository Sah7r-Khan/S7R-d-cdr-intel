"""Anomaly detection, risk scoring and clustering."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np


def is_anomalous(calls_per_day: int, threshold: int = 100) -> bool:
    """Simple volume rule: more than `threshold` calls in a day is flagged for review."""
    return calls_per_day > threshold


def zscore_outliers(values: Sequence[float], z: float = 3.0) -> list[int]:
    """Indexes of values more than `z` standard deviations from the mean."""
    arr = np.asarray(values, dtype=float)
    if arr.size < 3 or arr.std() == 0:
        return []
    return [int(i) for i in np.where(np.abs((arr - arr.mean()) / arr.std()) > z)[0]]


def risk_score(calls: int, contacts: int, towers: int,
               max_calls: int = 200, max_contacts: int = 100, max_towers: int = 20) -> float:
    """Weighted 0-100 score. Each input is capped and scaled so no single feature dominates."""
    def scaled(v: int, cap: int) -> float:
        return min(max(v, 0), cap) / cap
    return round(100 * (0.4 * scaled(calls, max_calls)
                        + 0.3 * scaled(contacts, max_contacts)
                        + 0.3 * scaled(towers, max_towers)), 1)


def risk_band(score: float) -> str:
    return "high" if score >= 70 else "medium" if score >= 40 else "low"


def cluster(features: Sequence[Sequence[float]], eps: float = 0.5, min_samples: int = 2) -> list[int]:
    """DBSCAN cluster labels (-1 = noise). Features are standardised first."""
    from sklearn.cluster import DBSCAN
    from sklearn.preprocessing import StandardScaler

    x = np.asarray(features, dtype=float)
    if x.ndim != 2 or len(x) == 0:
        return []
    x = StandardScaler().fit_transform(x)
    return [int(v) for v in DBSCAN(eps=eps, min_samples=min_samples).fit_predict(x)]


@dataclass(frozen=True)
class Alert:
    number: str
    reason: str
    score: float


def check_alert(number: str, calls_per_day: int, contacts: int = 0, towers: int = 0,
                threshold: int = 100) -> Alert | None:
    if not is_anomalous(calls_per_day, threshold):
        return None
    return Alert(number, f"{calls_per_day} calls/day exceeds {threshold}",
                 risk_score(calls_per_day, contacts, towers))
