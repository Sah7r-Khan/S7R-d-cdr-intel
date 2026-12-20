"""Configuration loaded from environment variables (see .env.example). No secrets in code."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


def _required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Environment variable {name} is required")
    return value


@dataclass(frozen=True)
class PostgresConfig:
    dbname: str = field(default_factory=lambda: os.environ.get("POSTGRES_DB", "cdrdb"))
    user: str = field(default_factory=lambda: os.environ.get("POSTGRES_USER", "postgres"))
    password: str = field(default_factory=lambda: _required("POSTGRES_PASSWORD"))
    host: str = field(default_factory=lambda: os.environ.get("POSTGRES_HOST", "localhost"))
    port: int = field(default_factory=lambda: int(os.environ.get("POSTGRES_PORT", "5432")))


@dataclass(frozen=True)
class Neo4jConfig:
    uri: str = field(default_factory=lambda: os.environ.get("NEO4J_URI", "bolt://localhost:7687"))
    user: str = field(default_factory=lambda: os.environ.get("NEO4J_USER", "neo4j"))
    password: str = field(default_factory=lambda: _required("NEO4J_PASSWORD"))


def anomaly_threshold() -> int:
    return int(os.environ.get("ANOMALY_CALLS_PER_DAY", "100"))


def api_key() -> str:
    return _required("API_KEY")
