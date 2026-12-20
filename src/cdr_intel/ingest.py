"""CSV ingestion: validate, aggregate, then bulk-load into Postgres and Neo4j."""
from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from .models import CallRecord, ValidationError

log = logging.getLogger(__name__)


@dataclass
class IngestResult:
    accepted: int = 0
    rejected: int = 0
    errors: list[str] = field(default_factory=list)


def parse_csv(path: str | Path) -> tuple[list[CallRecord], IngestResult]:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = {"caller", "receiver", "duration"} - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {sorted(missing)}")
    records: list[CallRecord] = []
    result = IngestResult()
    for i, row in enumerate(df.to_dict("records"), start=2):  # line 1 is the header
        try:
            records.append(CallRecord.from_row(row))
            result.accepted += 1
        except (ValidationError, KeyError) as exc:
            result.rejected += 1
            if len(result.errors) < 50:
                result.errors.append(f"line {i}: {exc}")
    return records, result


def aggregate_edges(records: list[CallRecord]) -> list[dict]:
    agg: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    for r in records:
        slot = agg[(r.caller, r.receiver)]
        slot[0] += 1
        slot[1] += r.duration
    return [{"caller": c, "receiver": rcv, "count": n, "total": t}
            for (c, rcv), (n, t) in agg.items()]


def load_csv(path: str | Path, graph, conn_factory) -> IngestResult:
    """Load a CSV into Postgres (row level) and the graph (aggregated edges)."""
    from psycopg2.extras import execute_values

    records, result = parse_csv(path)
    if not records:
        return result
    rows = [(r.caller, r.receiver, r.duration, r.started_at, r.tower_id) for r in records]
    with conn_factory() as conn, conn.cursor() as cur:
        execute_values(
            cur,
            "INSERT INTO cdr_records (caller, receiver, duration, started_at, tower_id) VALUES %s",
            rows, page_size=1000,
        )
    graph.add_calls(aggregate_edges(records))
    log.info("ingested %d rows (%d rejected)", result.accepted, result.rejected)
    return result
