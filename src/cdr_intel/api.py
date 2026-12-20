"""REST API. Every route except / requires the X-API-Key header."""
from __future__ import annotations

import hmac

from fastapi import Depends, FastAPI, Header, HTTPException, Query

from . import config
from .db import GraphStore
from .models import ValidationError, normalize_number

app = FastAPI(title="CDR Intelligence API", version="2.0.0")
_graph: GraphStore | None = None


def get_graph() -> GraphStore:
    global _graph
    if _graph is None:
        _graph = GraphStore()
    return _graph


def require_key(x_api_key: str = Header(default="")) -> None:
    if not hmac.compare_digest(x_api_key.encode(), config.api_key().encode()):
        raise HTTPException(status_code=401, detail="invalid or missing API key")


def _number(value: str) -> str:
    try:
        return normalize_number(value)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/")
def home():
    return {"status": "ok", "service": "cdr-intel"}


@app.get("/contacts/{number}", dependencies=[Depends(require_key)])
def contacts(number: str, limit: int = Query(50, ge=1, le=500), graph: GraphStore = Depends(get_graph)):
    n = _number(number)
    return {"number": n, "contacts": graph.contacts_of(n, limit)}


@app.get("/risk/{number}", dependencies=[Depends(require_key)])
def risk(number: str, calls_per_day: int = Query(..., ge=0), towers: int = Query(0, ge=0),
         graph: GraphStore = Depends(get_graph)):
    from .analytics import risk_band, risk_score

    n = _number(number)
    contact_count = len(graph.contacts_of(n, 1000))
    score = risk_score(calls_per_day, contact_count, towers)
    return {"number": n, "score": score, "band": risk_band(score), "contacts": contact_count}
