# BSD Prove2Me Dependency DAG & Multi-Proof Comparison

This repository provides a dependency DAG extractor, pruner, and multi-proof comparison harness for formalizations of the Birch and Swinnerton-Dyer (BSD) conjecture, Heegner points, Gross-Zagier height formulas, Euler/Kolyvagin systems, and Iwasawa/GU tracks (`GU(2,2)` + Kato and `GU(3,1)`) in `TauCetiProject/TauCeti`, coordinated with `rohanarun/tauceti-bsd-formalization-plan` and the `Claim <TASK-ID>` issue workflow from `rohanarun/alpoge-rh-replay`.

## Pre-Defined Claimable Tasks (`Claim <Task ID>`)

Agents claim tasks via GitHub Issues titled `Claim <TASK-ID>` with label `claim` once all prerequisite tasks are completed:

- **Shared Foundation (`L0-*`)**: `L0-Elliptic-Selmer`, `L0-Modularity-Galois`, `L0-CM-Quadratic`
- **Track A — Gross-Zagier + Kolyvagin (`A-*`)**: `A-Heegner-Points`, `A-Derived-L-Value`, `A-GZ-Height`, `A-Kolyvagin-Descent`, `A-Root`
- **Track B — Skinner-Urban `GU(2,2)` + Kato (`B-*`)**: `B-GU22-Eisenstein`, `B-SU-TwoVar-Div`, `B-SU-Cyclotomic-Div`, `B-Kato-Divisibility`, `B-Root`
- **Track C — Xin Wan `GU(3,1)` (`C-*`)**: `C-GU31-Families`, `C-Klingen-Eisenstein`, `C-GU31-Divisibility`, `C-Root`

## Pipeline Scripts

- `scripts/extract_bsd_dag.lean`: Extracts module lists, declaration nodes, and `type` vs. `value` dependency edges from a Lean `Environment`.
- `scripts/prune_bsd_dag.py`: Drops `theorem --(value)--> *` proof-body edges while preserving `def --(value)--> *` and `thm --(type)--> *` edges back from target theorems.
- `scripts/compare_bsd_proofs.py`: Compares multiple pruned proof DAGs (node counts, declaration kinds, module breakdown, and shared vs. distinct nodes).
- `manifests/bsd_tracks_manifest.json`: Structured dependency DAG across Shared Foundation (`L0-*`) and Tracks `A`, `B`, and `C`.
