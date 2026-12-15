"""Parity check: the commands of the workflow in test-levels.toml against the full level.

Standard library only. It does not import runner code.
"""
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Known differences between the full level and the hosted workflow.
# The full level runs the offline unittest suite; hosted CI does not run it.
# This repository has no other known difference.
KNOWN_FULL_ONLY = ("unittest.defaultTestLoader.discover",)


def load_level(root=ROOT):
    data = tomllib.loads((root / "test-levels.toml").read_text(encoding="utf-8"))
    return data, data["levels"]["full"]


def workflow_commands(text):
    """Return the `run:` commands of a workflow (single-line form)."""
    found = []
    for line in text.splitlines():
        m = re.match(r"^\s*(?:-\s+)?run:\s*(\S.*?)\s*$", line)
        if m:
            found.append(m.group(1))
    return found


def parity_errors(level, wf_text):
    """Errors when workflow commands and the full level differ beyond the known differences."""
    wf = workflow_commands(wf_text)
    full = list(level["commands"])
    ci_only = list(level.get("ci_only", []))
    errors = []
    for cmd in wf:
        if cmd not in full and cmd not in ci_only:
            errors.append(f"workflow command not in the full level or ci_only: {cmd}")
    for cmd in full:
        if cmd not in wf and not any(k in cmd for k in KNOWN_FULL_ONLY):
            errors.append(f"full command not in the workflow and not a known difference: {cmd}")
    for cmd in ci_only:
        if cmd not in wf:
            errors.append(f"ci_only command not in the workflow: {cmd}")
    return errors


def check_all():
    """Return a list of failures. A plain script, not a unittest class, so that
    unittest discovery of tests/ finds no new test ID (the IDs equal the audit)."""
    fails = []
    data, level = load_level()
    if data.get("schema_version") != 1:
        fails.append("schema_version must be 1")
    if not level.get("commands"):
        fails.append("full level has no commands")
    tm = level.get("timeout_minutes")
    if not isinstance(tm, int) or tm < 10:
        fails.append("timeout_minutes must be an integer of at least 10")
    if level.get("ids") != "unittest-verbose":
        fails.append("ids must be unittest-verbose")
    if set(data["levels"]) != {"full"}:
        fails.append("only the full level is declared")
    wf = level.get("ci_workflow")
    if wf:
        path = ROOT / wf
        if not path.is_file():
            fails.append(f"ci_workflow not found: {wf}")
        else:
            text = path.read_text(encoding="utf-8")
            fails.extend(parity_errors(level, text))
            changed = text.replace("plan_preflight.py --all", "plan_preflight.py")
            if changed == text or not parity_errors(level, changed):
                fails.append("a changed workflow copy was not found")
            extra = dict(level, commands=level["commands"] + ["python3 other.py"])
            if not parity_errors(extra, text):
                fails.append("a changed level copy was not found")
    return fails


if __name__ == "__main__":
    problems = check_all()
    for p in problems:
        print("FAIL:", p)
    print("parity: ok" if not problems else "parity: failed")
    sys.exit(1 if problems else 0)
