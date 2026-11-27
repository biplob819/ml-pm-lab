#!/usr/bin/env python3
"""Record a product decision made by the class, and turn its D node green.

Writes the values into decisions/product.toml, adds a D-<k> entry to docs/decisions.md
if there is none, then starts the node, runs every gate and flips it green.

Usage:
    python3 harness/decide.py D2 choice=90 --why "Shorter windows flag normal order gaps" --vote "62% of 41"
    python3 harness/decide.py D6 choice=total_error pass_mark=0.15 --why "Finance plans on the sum"
    python3 harness/decide.py D5 choice=revenue_at_risk --why "..." --run src/call_list.py   # rerun a script before the gates
    python3 harness/decide.py D2 --show        # print the question and the current value
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import tomllib

from harness_lib import ROOT
from node_done import finish

TOML = ROOT / "decisions" / "product.toml"
LOG = ROOT / "docs" / "decisions.md"


def literal(value: str) -> str:
    try:
        float(value)
        return value
    except ValueError:
        return json.dumps(value)


def set_values(text: str, table: str, values: dict[str, str]) -> str:
    m = re.search(rf"(?ms)^\[{table}\]\n(.*?)(?=^\[|\Z)", text)
    if not m:
        raise SystemExit(f"[{table}] not found in {TOML.name}")
    body = m.group(1)
    for key, value in values.items():
        line = f"{key} = {literal(value)}"
        if re.search(rf"(?m)^{key} = ", body):
            body = re.sub(rf"(?m)^{key} = .*$", lambda _: line, body)
        else:
            body = body.rstrip("\n") + f"\n{line}\n"
    return text[: m.start(1)] + body + text[m.end(1) :]


def log_entry(table: str, entry: dict, why: str, vote: str) -> None:
    k = table[1:]
    text = LOG.read_text(encoding="utf-8")
    if re.search(rf"(?m)^## D-{k}:", text):
        return
    values = ", ".join(f"{key} = {v}" for key, v in entry.items() if key not in ("question", "rationale", "decided_by"))
    LOG.write_text(
        text.rstrip()
        + f"\n\n## D-{k}: {entry['question']}\n\n"
        f"**Date:** {dt.date.today().isoformat()} · **Decided by:** owner with the class ({vote or 'poll'}) · **Node:** {table}.1\n\n"
        f"**Decision:** {values}\n**Why:** {why}\n"
        f"**Strongest argument against:** (from the minority view in class)\n**Reopen if:** (agreed in class)\n",
        encoding="utf-8",
    )


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Record a class decision and converge its D node.")
    ap.add_argument("table", help="decision id, e.g. D2")
    ap.add_argument("values", nargs="*", help="key=value pairs, e.g. choice=90")
    ap.add_argument("--why", default="", help="the rationale, in one sentence")
    ap.add_argument("--vote", default="", help="the poll result, e.g. '62%% of 41'")
    ap.add_argument("--run", action="append", default=[], help="a src/ script to rerun after recording, before the gates")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv)
    table = a.table.upper()
    entry = tomllib.loads(TOML.read_text(encoding="utf-8")).get(table)
    if entry is None:
        raise SystemExit(f"unknown decision {table}")
    if a.show:
        for key, v in entry.items():
            print(f"{key}: {v}")
        return 0
    if len(a.why) < 20:
        raise SystemExit("--why needs a real rationale (20+ characters): it goes into the decision log.")
    values = dict(v.split("=", 1) for v in a.values)
    if "choice" not in values:
        raise SystemExit("give at least choice=<value>")
    values["rationale"] = a.why
    values["decided_by"] = f"class vote {dt.date.today().isoformat()}" + (f" ({a.vote})" if a.vote else "")
    TOML.write_text(set_values(TOML.read_text(encoding="utf-8"), table, values), encoding="utf-8")
    entry = tomllib.loads(TOML.read_text(encoding="utf-8"))[table]
    log_entry(table, entry, a.why, a.vote)
    print(f"Recorded {table}: " + ", ".join(f"{k}={v}" for k, v in values.items() if k not in ("rationale", "decided_by")))
    node = f"{table}.1"
    start = subprocess.run([sys.executable, str(ROOT / "harness" / "node_start.py"), node, "--mark-building"], cwd=ROOT)
    if start.returncode != 0:
        return 1
    venv = ROOT / ".venv" / "bin" / "python"
    for script in a.run:
        if subprocess.run([str(venv) if venv.exists() else sys.executable, script], cwd=ROOT).returncode != 0:
            print(f"{script} failed; {node} stays building.")
            return 1
    return finish(node)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
