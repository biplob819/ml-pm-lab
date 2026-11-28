"""W0.1: the project rules exist and the repository is reproducible."""

import re

from config import ROOT


def test_claude_md_states_the_build_rules():
    text = (ROOT / "CLAUDE.md").read_text().lower()
    for rule in ("seed 42", "cut-off", "rerun", "short summaries", "decisions/product.toml"):
        assert rule in text, f"CLAUDE.md is missing the rule about {rule!r}"


def test_requirements_are_pinned():
    lines = [x.strip() for x in (ROOT / "requirements.txt").read_text().splitlines() if x.strip()]
    for pkg in ("pandas", "scikit-learn", "matplotlib", "openpyxl", "python-docx"):
        assert any(x.startswith(pkg + "==") for x in lines), f"{pkg} is not pinned"
    assert all(re.match(r"^[A-Za-z0-9_.-]+==[0-9][^ ]*$", x) for x in lines)


def test_readme_states_the_decision():
    text = (ROOT / "README.md").read_text()
    assert "200" in text and "churn" in text.lower() and "revenue" in text.lower()


def test_raw_data_and_models_stay_out_of_git():
    ignored = (ROOT / ".gitignore").read_text().split()
    assert "data/" in ignored and "models/" in ignored
