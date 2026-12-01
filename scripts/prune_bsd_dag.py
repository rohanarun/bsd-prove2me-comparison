#!/usr/bin/env python3
"""Prune a raw Lean constant DAG into a compact proof-comparison DAG."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict, deque
from pathlib import Path


def prune_dag(raw: dict, targets: list[str], keep_internal: bool = False) -> dict:
    nodes_by_id = {n["id"]: n for n in raw.get("nodes", [])}
    edges = raw.get("edges", [])

    # Keep all `type` edges and `value` edges from non-theorem nodes (e.g., definitions).
    # Drop `value` edges from theorems by proof irrelevance unless needed for inspection.
    adj: dict[str, list[dict]] = defaultdict(list)
    for e in edges:
        src = e["src"]
        dst = e["dst"]
        site = e.get("site", "type")
        src_kind = nodes_by_id.get(src, {}).get("kind", "")
        if site == "value" and src_kind == "theorem":
            continue
        if not keep_internal and ("._@" in dst or "._" in dst.split(".")[-1]):
            continue
        adj[src].append(e)

    # Backward reachability from requested targets (or all root theorems if none specified).
    seeds = [t for t in targets if t in nodes_by_id]
    if not seeds:
        has_incoming = {e["dst"] for e in edges if e.get("site") == "type"}
        seeds = [
            nid
            for nid, n in nodes_by_id.items()
            if n.get("kind") == "theorem" and nid not in has_incoming
        ]

    visited: set[str] = set()
    queue: deque[str] = deque(seeds)
    kept_edges: list[dict] = []

    while queue:
        cur = queue.popleft()
        if cur in visited:
            continue
        visited.add(cur)
        for e in adj.get(cur, []):
            kept_edges.append(e)
            nxt = e["dst"]
            if nxt in nodes_by_id and nxt not in visited:
                queue.append(nxt)

    kept_nodes = [nodes_by_id[nid] for nid in sorted(visited) if nid in nodes_by_id]
    return {
        "targets": seeds,
        "modules": raw.get("modules", []),
        "nodes": kept_nodes,
        "edges": kept_edges,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Prune BSD/TauCeti DAG for proof comparison.")
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_json", type=Path)
    parser.add_argument("--target", action="append", default=[], help="Target declaration ID")
    parser.add_argument("--keep-internal", action="store_true")
    args = parser.parse_args()

    raw = json.loads(args.input_json.read_text(encoding="utf-8"))
    pruned = prune_dag(raw, args.target, keep_internal=args.keep_internal)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(pruned, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
