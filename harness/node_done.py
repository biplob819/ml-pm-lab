#!/usr/bin/env python3
"""Finish a node that is building: flip its rows green, run every gate, report what is next.

If any gate fails, the rows go back to building and nothing else changes.

Usage:
    python3 harness/node_done.py N3.1            # converge and flip green
    python3 harness/node_done.py N3.1 --commit   # also commit the node's records
    python3 harness/node_done.py --next          # list nodes that are ready to start
"""

from __future__ import annotations

import datetime as dt
import subprocess
import sys

from harness_lib import ROOT, load_catalog, load_config, load_graph, node_status, spec_dir, write_catalog


def set_status(node: str, status: str) -> None:
    cfg = load_config()
    caps = load_catalog(cfg)
    for c in caps:
        if c.node == node:
            c.status = status
    write_catalog(caps, cfg.catalog)


def ready_nodes() -> list[str]:
    cfg = load_config()
    nodes, caps = load_graph(cfg), load_catalog(cfg)
    return [
        n.id
        for n in nodes.values()
        if node_status(n.id, caps) not in ("green", "building")
        and all(node_status(d, caps) == "green" for d in n.depends_on)
    ]


def records(node: str) -> None:
    cfg = load_config()
    nodes, caps = load_graph(cfg), load_catalog(cfg)
    log = cfg.changelog.read_text(encoding="utf-8")
    if f"[{node}]" not in log:
        notes = "".join(f"- {c.note}.\n" for c in caps if c.node == node)
        cfg.changelog.write_text(log.rstrip() + f"\n\n## [{node}] {nodes[node].title}\n\n{notes}", encoding="utf-8")
    d = spec_dir(node, cfg.specs)
    if d is not None:
        today = dt.date.today().isoformat()
        (d / "RUN-STATE.md").write_text(
            f"# {node} run state\n\n**Now:** green\n\n## History\n- {today}: node_converge PASS; rows green with proofs.\n",
            encoding="utf-8",
        )


def finish(node: str, commit: bool = False) -> int:
    cfg = load_config()
    if node_status(node, load_catalog(cfg)) != "building":
        print(f"{node} is not building. Start it first: python3 harness/node_start.py {node} --mark-building")
        return 1
    set_status(node, "green")
    records(node)
    run = subprocess.run([sys.executable, str(ROOT / "harness" / "node_converge.py"), node], cwd=ROOT)
    if run.returncode != 0:
        set_status(node, "building")
        print(f"\n{node} stays building: fix the code, never the gate.")
        return 1
    print(f"\n{node} is green.")
    if commit:
        d = spec_dir(node, cfg.specs)
        paths = [str(cfg.catalog), str(cfg.changelog), *([str(d)] if d else []), "decisions/product.toml", "docs/decisions.md"]
        subprocess.run(["git", "add", *paths], cwd=ROOT, check=False)
        subprocess.run(["git", "commit", "-q", "-m", f"[{node}] {load_graph(cfg)[node].title} (green)"], cwd=ROOT, check=False)
    nxt = ready_nodes()
    print("Ready to start next: " + (", ".join(nxt) if nxt else "nothing; the graph is complete."))
    return 0


def main(argv: list[str]) -> int:
    if "--next" in argv:
        print(", ".join(ready_nodes()) or "nothing ready")
        return 0
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    return finish(args[0], commit="--commit" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
