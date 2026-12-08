#!/usr/bin/env python3
"""Executable acceptance checks that need more than a one-line command. Standard library only.

Checks:
  1. The validator rejects a skill whose `name` differs from its folder (negative test).
  2. Every skill has a `## Guardrails` section with the shared rules.
  3. README.md explains the no-terminal (claude.ai) path before the first code block.
  4. The self-test of each evaluation kit in evals/<skill>/ passes.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARDRAIL_TERMS = ["ghost-write", "coaching questions", "gap list", "disclose", "confidential"]
failures: list[str] = []


def check_validator_rejects_bad_name() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "dist"))
        skill_md = next(copy.glob("plugins/*/skills/*/SKILL.md"))
        text = skill_md.read_text(encoding="utf-8")
        skill_md.write_text(re.sub(r"(?m)^name:.*$", "name: wrong-name", text, count=1), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(copy / "scripts" / "validate.py"), str(copy)],
            capture_output=True, text=True,
        )
        expected = str(skill_md.relative_to(copy))
        if result.returncode == 0:
            failures.append("validator accepted a skill whose name differs from its folder")
        elif expected not in result.stdout:
            failures.append(f"validator output does not name the broken file {expected}")


def check_guardrails() -> None:
    for skill_md in sorted(ROOT.glob("plugins/*/skills/*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        m = re.search(r"(?ms)^## Guardrails\s*$(.*?)(?=^## |\Z)", text)
        where = skill_md.relative_to(ROOT)
        if not m:
            failures.append(f"{where}: missing '## Guardrails' section")
            continue
        section = m.group(1).lower()
        for term in GUARDRAIL_TERMS:
            if term not in section:
                failures.append(f"{where}: Guardrails section does not mention '{term}'")


def check_readme_order() -> None:
    lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    first_claude_ai = next((i for i, l in enumerate(lines) if "claude.ai" in l.lower()), None)
    first_code = next((i for i, l in enumerate(lines) if l.startswith("```")), None)
    if first_claude_ai is None:
        failures.append("README.md: no claude.ai (no-terminal) install path")
    elif first_code is not None and first_code < first_claude_ai:
        failures.append("README.md: a code block appears before the no-terminal install path")


def check_eval_kits() -> None:
    for selftest in sorted(ROOT.glob("evals/*/harness/eval.py")):
        result = subprocess.run([sys.executable, str(selftest), "selftest"], capture_output=True, text=True)
        if result.returncode != 0:
            failures.append(f"{selftest.relative_to(ROOT)} selftest failed:\n{result.stdout[-2000:]}{result.stderr[-2000:]}")


def main() -> int:
    check_validator_rejects_bad_name()
    check_guardrails()
    check_readme_order()
    check_eval_kits()
    if failures:
        print(f"Self-test failed with {len(failures)} problem(s):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("Self-test passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
