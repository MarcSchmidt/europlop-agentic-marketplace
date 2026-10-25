#!/usr/bin/env python3
"""Check that the marketplace and every skill are consistent. Python 3 standard library only.

Exit code 0 = all good, 1 = problems found (listed on stdout).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
MANIFEST = ROOT / ".claude-plugin" / "marketplace.json"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FORBIDDEN_TERMS = ["qaware"]
FORBIDDEN_SCAN_EXCLUDES = [ROOT / "scripts" / "validate.py", ROOT / ".git"]
TEXT_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".py", ".sh", ".txt", ""}

errors: list[str] = []


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def parse_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append(f"{rel(path)}: missing YAML frontmatter (file must start with '---')")
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        errors.append(f"{rel(path)}: frontmatter is not closed with '---'")
        return {}
    data = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            value = m.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            data[m.group(1)] = value
    return data


def check_skill(skill_md: Path) -> None:
    fm = parse_frontmatter(skill_md)
    folder = skill_md.parent.name
    name = fm.get("name", "")
    description = fm.get("description", "")
    if not name:
        errors.append(f"{rel(skill_md)}: frontmatter needs 'name'")
    elif name != folder:
        errors.append(f"{rel(skill_md)}: name '{name}' must equal folder name '{folder}'")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel(skill_md)}: name '{name}' must be lowercase letters/digits/hyphens, max 64 chars")
    if not description:
        errors.append(f"{rel(skill_md)}: frontmatter needs 'description'")
    elif len(description) > 1024:
        errors.append(f"{rel(skill_md)}: description has {len(description)} chars (max 1024)")


def check_manifest() -> None:
    if not MANIFEST.is_file():
        errors.append(f"missing {rel(MANIFEST)}")
        return
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{rel(MANIFEST)}: invalid JSON ({exc})")
        return
    for key in ("name", "owner", "plugins"):
        if key not in data:
            errors.append(f"{rel(MANIFEST)}: missing '{key}'")
    listed = set()
    for i, plugin in enumerate(data.get("plugins", [])):
        pname = plugin.get("name", "")
        where = f"{rel(MANIFEST)}: plugins[{i}] ({pname or '?'})"
        for key in ("name", "description", "source"):
            if not plugin.get(key):
                errors.append(f"{where}: missing '{key}'")
        if pname and not NAME_RE.match(pname):
            errors.append(f"{where}: plugin name must be lowercase letters/digits/hyphens")
        source = plugin.get("source", "")
        if not source:
            continue
        pdir = (ROOT / source).resolve()
        listed.add(pdir)
        if not pdir.is_dir():
            errors.append(f"{where}: source folder '{source}' does not exist")
            continue
        if not (pdir / "README.md").is_file():
            errors.append(f"{where}: {rel(pdir)}/README.md is missing")
        skills = sorted(pdir.glob("skills/*/SKILL.md"))
        if not skills:
            errors.append(f"{where}: no skills/<name>/SKILL.md inside '{source}'")
        for skill_md in skills:
            check_skill(skill_md)
    plugins_dir = ROOT / "plugins"
    if plugins_dir.is_dir():
        for pdir in sorted(p for p in plugins_dir.iterdir() if p.is_dir()):
            if pdir.resolve() not in listed:
                errors.append(f"{rel(pdir)}: plugin folder is not listed in {rel(MANIFEST)}")


def check_forbidden_terms() -> None:
    excludes = [p.resolve() for p in FORBIDDEN_SCAN_EXCLUDES]
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        resolved = path.resolve()
        if any(resolved == ex or ex in resolved.parents for ex in excludes):
            continue
        try:
            text = path.read_text(encoding="utf-8").lower()
        except (UnicodeDecodeError, OSError):
            continue
        for term in FORBIDDEN_TERMS:
            if term in text:
                errors.append(f"{rel(path)}: contains forbidden term '{term}'")


def main() -> int:
    check_manifest()
    check_forbidden_terms()
    if errors:
        print(f"Validation failed with {len(errors)} problem(s):")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("Validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
