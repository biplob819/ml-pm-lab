#!/usr/bin/env python3
"""Run only the tests that are due: those cited as proof by rows that are building or green.

Lets a graph ship its tests up front (tests first) without failing the gate for nodes
that have not started. A node's tests become due the moment node_start marks it building.

A skipped, xfailed or xpassed due test fails the gate: a proof that did not run proves nothing.

Usage:
    python3 harness/due_tests.py [pytest args]     # e.g. -q
    python3 harness/due_tests.py --list            # print the due test files and exit
"""

from __future__ import annotations

import re
import subprocess
import sys

from harness_lib import ROOT, load_catalog, load_config

FILE_RE = re.compile(r'=\s*([^=›";]+)›"')


def due_files() -> list[str]:
    cfg = load_config()
    files: set[str] = set()
    for cap in load_catalog(cfg):
        if cap.status in ("building", "green"):
            files.update(m.strip() for m in FILE_RE.findall(cap.proof))
    return sorted(files)


def main(argv: list[str]) -> int:
    files = due_files()
    if "--list" in argv:
        print("\n".join(files) or "(no tests due)")
        return 0
    if not files:
        print("no tests due yet: no row is building or green")
        return 0
    py = ROOT / ".venv" / "bin" / "python"
    cmd = [str(py) if py.exists() else sys.executable, "-m", "pytest", "-rsxX", *argv, *files]
    run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    print(run.stdout[-4000:], run.stderr[-2000:], sep="")
    if run.returncode != 0:
        return run.returncode
    tail = run.stdout.strip().splitlines()[-1] if run.stdout.strip() else ""
    if re.search(r"\d+ (skipped|xfailed|xpassed)", tail):
        print("FAIL: due tests were skipped or xfailed; a proof must run and pass.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
