#!/usr/bin/env python3
"""Render the Mermaid diagrams in docs/architecture.md to docs/img/tech-architecture.png and data-flow.png.

Needs mermaid-cli (mmdc) and Chrome. Set MMDC to the mmdc binary, or install it once:
  cd ~/ML-Reg-class/faculty/tools && PUPPETEER_SKIP_DOWNLOAD=1 npm install @mermaid-js/mermaid-cli
Usage: python3 tools/render_diagrams.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MMDC = Path.home() / "ML-Reg-class" / "faculty" / "tools" / "node_modules" / ".bin" / "mmdc"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NAMES = ("tech-architecture", "data-flow")


def main() -> int:
    mmdc = Path(os.environ.get("MMDC", DEFAULT_MMDC))
    if not mmdc.exists():
        print(f"mmdc not found at {mmdc}. Set MMDC or install mermaid-cli (see the docstring).")
        return 1
    blocks = re.findall(r"```mermaid\n(.*?)```", (ROOT / "docs" / "architecture.md").read_text(), flags=re.S)
    if len(blocks) < 2:
        print("docs/architecture.md needs two Mermaid diagrams (tech architecture, then data flow).")
        return 1
    out = ROOT / "docs" / "img"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "pp.json").write_text(json.dumps({"executablePath": CHROME, "args": ["--no-sandbox"]}))
        (t / "cfg.json").write_text(json.dumps({"theme": "default", "themeVariables": {"fontFamily": "Arial", "fontSize": "15px"}}))
        failed = 0
        for name, src in zip(NAMES, blocks):
            (t / f"{name}.mmd").write_text(src)
            r = subprocess.run([str(mmdc), "-p", str(t / "pp.json"), "-c", str(t / "cfg.json"), "-i", str(t / f"{name}.mmd"),
                                "-o", str(out / f"{name}.png"), "-s", "2", "-b", "white"], capture_output=True, text=True)
            ok = r.returncode == 0
            failed += not ok
            print(f"{name}: {'docs/img/' + name + '.png' if ok else 'FAILED ' + (re.findall(r'Parse error.*', r.stderr) or [r.stderr[-300:]])[0]}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
