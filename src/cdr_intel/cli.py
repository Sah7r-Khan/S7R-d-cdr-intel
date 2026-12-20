"""Command line: `cdr-intel ingest data/sample_cdr.csv`, `cdr-intel serve`."""
from __future__ import annotations

import argparse
import logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cdr-intel")
    sub = parser.add_subparsers(dest="cmd", required=True)
    ing = sub.add_parser("ingest", help="load a CDR CSV")
    ing.add_argument("csv")
    srv = sub.add_parser("serve", help="run the API")
    srv.add_argument("--host", default="127.0.0.1")
    srv.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    if args.cmd == "ingest":
        from .db import GraphStore, postgres_conn
        from .ingest import load_csv

        graph = GraphStore()
        try:
            graph.ensure_schema()
            result = load_csv(args.csv, graph, postgres_conn)
        finally:
            graph.close()
        print(f"accepted={result.accepted} rejected={result.rejected}")
        for err in result.errors[:10]:
            print("  ", err)
        return 0 if result.accepted else 1

    import uvicorn

    uvicorn.run("cdr_intel.api:app", host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
