#!/usr/bin/env python3
"""Compare multiple pruned BSD / TauCeti proof DAGs side by side."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def summarize_dag(dag: dict) -> dict:
    nodes = dag.get("nodes", [])
    edges = dag.get("edges", [])
    by_kind: dict[str, int] = {}
    by_module: dict[str, int] = {}
    for n in nodes:
        k = n.get("kind", "unknown")
        m = n.get("module", "<unknown>")
        by_kind[k] = by_kind.get(k, 0) + 1
        by_module[m] = by_module.get(m, 0) + 1
    return {
        "targets": dag.get("targets", []),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "by_kind": by_kind,
        "by_module": by_module,
    }


def compare_dags(dags: dict[str, dict]) -> dict:
    summaries = {name: summarize_dag(d) for name, d in dags.items()}
    node_sets = {name: {n["id"] for n in d.get("nodes", [])} for name, d in dags.items()}
    all_nodes = set().union(*node_sets.values()) if node_sets else set()
    shared_all = set.intersection(*node_sets.values()) if node_sets else set()
    return {
        "proofs": summaries,
        "total_union_nodes": len(all_nodes),
        "shared_across_all_proofs": sorted(shared_all),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare multiple pruned proof DAGs.")
    parser.add_argument("inputs", nargs="+", type=Path, help="Pruned DAG JSON files")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    dags = {}
    for p in args.inputs:
        data = json.loads(p.read_text(encoding="utf-8"))
        dags[p.stem] = data

    report = compare_dags(dags)
    rendered = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
