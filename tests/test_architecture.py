"""N7.1: the architecture and data-flow diagrams match the code that exists."""

import re

from config import ROOT

DOC = ROOT / "docs" / "architecture.md"


def _mermaid_blocks():
    return re.findall(r"```mermaid\n(.*?)```", DOC.read_text(), flags=re.S)


def test_architecture_has_both_diagrams():
    text = DOC.read_text()
    assert "## Tech architecture" in text and "## Data flow" in text
    assert len(_mermaid_blocks()) >= 2


def test_every_script_appears_in_the_diagrams():
    diagrams = "\n".join(_mermaid_blocks())
    scripts = sorted(p.stem for p in (ROOT / "src").glob("*.py") if p.stem not in ("common", "config", "data"))
    missing = [s for s in scripts if not re.search(rf"\b{s}(\.py)?\b", diagrams)]
    assert not missing, f"scripts not drawn: {missing}"
