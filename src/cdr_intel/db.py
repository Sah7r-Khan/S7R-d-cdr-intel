"""Database access: Postgres (records) and Neo4j (call graph)."""
from __future__ import annotations

from collections.abc import Iterable
from contextlib import contextmanager
from typing import Any

from .config import Neo4jConfig, PostgresConfig


@contextmanager
def postgres_conn():
    import psycopg2

    conn = psycopg2.connect(**PostgresConfig().__dict__)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class GraphStore:
    """Thin wrapper over the Neo4j driver. All queries are parameterised."""

    def __init__(self, driver=None):
        if driver is None:
            from neo4j import GraphDatabase

            cfg = Neo4jConfig()
            driver = GraphDatabase.driver(cfg.uri, auth=(cfg.user, cfg.password))
        self._driver = driver

    def close(self) -> None:
        self._driver.close()

    def run(self, query: str, params: dict | None = None) -> list[dict[str, Any]]:
        with self._driver.session() as session:
            return [r.data() for r in session.run(query, params or {})]

    def ensure_schema(self) -> None:
        self.run("CREATE CONSTRAINT sim_number IF NOT EXISTS "
                 "FOR (s:SIM) REQUIRE s.number IS UNIQUE")

    def add_calls(self, calls: Iterable[dict]) -> None:
        """Batch upsert. Repeated calls between two SIMs aggregate into one edge."""
        self.run(
            """
            UNWIND $rows AS row
            MERGE (a:SIM {number: row.caller})
            MERGE (b:SIM {number: row.receiver})
            MERGE (a)-[r:CALLED]->(b)
            ON CREATE SET r.count = row.count, r.total_duration = row.total
            ON MATCH  SET r.count = r.count + row.count,
                          r.total_duration = r.total_duration + row.total
            """,
            {"rows": list(calls)},
        )

    def contacts_of(self, number: str, limit: int = 100) -> list[dict]:
        return self.run(
            """
            MATCH (a:SIM {number: $n})-[r:CALLED]->(b:SIM)
            RETURN a.number AS caller, b.number AS receiver,
                   r.count AS calls, r.total_duration AS total_duration
            ORDER BY r.count DESC LIMIT $limit
            """,
            {"n": number, "limit": limit},
        )
