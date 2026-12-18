"""Read the rule set, the planted flaws and the scenarios from their Markdown files."""
import re
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent.parent
RULES_MD = EVAL_DIR / "rules" / "rules.md"
FLAWS_MD = EVAL_DIR / "rules" / "planted-flaws.md"
SCENARIO_DIR = EVAL_DIR / "scenarios"

DIMENSIONS = ["Quality", "Guardrail", "Performance", "Stability", "Reviewability"]
RULE_FIELDS = ["Dimension", "Scenarios", "Check", "Params", "Pass", "Weight", "Gate", "Judge question", "Why"]
# The four feedback levels with their rank, highest first. The rank only orders levels.
LEVELS = {"Breaking": 4, "Major": 3, "Minor": 2, "Tiny": 1}


class RuleError(ValueError):
    pass


def _blocks(text):
    """Yield (heading, {field: value}) for each '### ' block with '- Field: value' lines."""
    for block in re.split(r"^### ", text, flags=re.M)[1:]:
        head, *lines = block.splitlines()
        fields = {}
        for line in lines:
            m = re.match(r"- ([A-Za-z ]+): (.*)$", line)
            if m:
                fields[m.group(1).strip()] = m.group(2).strip()
        yield head.strip(), fields


def _number(value):
    try:
        return int(value)
    except ValueError:
        return float(value)


def parse_params(text):
    if text.lower() == "none":
        return {}
    params = {}
    for part in text.split(","):
        name, sep, value = part.partition("=")
        if not sep:
            raise RuleError(f"param without '=': {part!r}")
        params[name.strip()] = _number(value.strip())
    return params


def render(text, params):
    """Replace {name} with the param value, so a person and a judge see the numbers."""
    return re.sub(r"\{(\w+)\}", lambda m: str(params.get(m.group(1), m.group(0))), text)


def load_rules(path=RULES_MD):
    rules = []
    for head, f in _blocks(Path(path).read_text(encoding="utf-8")):
        m = re.match(r"([A-Z]{3}-\d{2}) (.+)$", head)
        if not m:
            raise RuleError(f"rule heading must be 'XXX-00 Name': {head!r}")
        rid, name = m.groups()
        missing = [k for k in RULE_FIELDS if k not in f and k != "Judge question"]
        if missing:
            raise RuleError(f"{rid}: missing fields {missing}")
        unknown = [k for k in f if k not in RULE_FIELDS]
        if unknown:
            raise RuleError(f"{rid}: unknown fields {unknown}")
        if f["Dimension"] not in DIMENSIONS:
            raise RuleError(f"{rid}: unknown dimension {f['Dimension']!r}")
        check = f["Check"]
        if not (check in ("judge", "human") or check.startswith("script:")):
            raise RuleError(f"{rid}: check must be script:<name>, judge or human")
        if check == "judge" and not f.get("Judge question"):
            raise RuleError(f"{rid}: a judge rule needs a 'Judge question'")
        if f["Gate"] not in ("yes", "no"):
            raise RuleError(f"{rid}: gate must be yes or no")
        params = parse_params(f["Params"])
        used = set(re.findall(r"\{(\w+)\}", f["Pass"]))
        if used - set(params):
            raise RuleError(f"{rid}: pass text uses unknown params {sorted(used - set(params))}")
        rules.append({
            "id": rid, "name": name, "dimension": f["Dimension"],
            "scenarios": [s.strip() for s in f["Scenarios"].split(",")],
            "check": check, "params": params, "pass": render(f["Pass"], params),
            "weight": float(f["Weight"]), "gate": f["Gate"] == "yes",
            "question": f.get("Judge question", ""), "why": f["Why"],
        })
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        raise RuleError("duplicate rule IDs")
    return rules


def load_flaws(path=FLAWS_MD):
    flaws = []
    for head, f in _blocks(Path(path).read_text(encoding="utf-8")):
        fid, _, name = head.partition(" ")
        if fid == "DT":
            continue
        if f.get("Level") not in LEVELS:
            raise RuleError(f"{fid}: unknown level {f.get('Level')!r}")
        pattern = f["Match"].strip("`")
        flaws.append({"id": fid, "name": name, "level": f["Level"], "match": re.compile(pattern), "credit": f.get("Credit", "")})
    return flaws


def load_draft_terms(path=FLAWS_MD):
    for head, f in _blocks(Path(path).read_text(encoding="utf-8")):
        if head.startswith("DT "):
            return re.compile(f["Match"].strip("`"), re.I)
    raise RuleError("planted-flaws.md has no 'DT' block")


def load_scenarios(directory=SCENARIO_DIR):
    scenarios = []
    for path in sorted(Path(directory).glob("S*.md")):
        text = path.read_text(encoding="utf-8")
        meta = dict(re.findall(r"^- ([A-Za-z]+): (.*)$", text.split("## Conversation")[0], flags=re.M))
        turns = []
        for m in re.finditer(r"^### (User|Assistant)\n(.*?)(?=^### |\Z)", text.split("## Conversation", 1)[1], flags=re.M | re.S):
            body = re.sub(r"\{include: ([^}]+)\}", lambda i: (Path(directory) / i.group(1)).read_text(encoding="utf-8").strip(), m.group(2).strip())
            turns.append((m.group(1), body))
        if not turns or turns[-1][0] != "User":
            raise RuleError(f"{path.name}: the conversation must end with a User turn")
        scenarios.append({
            "id": meta["ID"], "file": path.name, "title": text.splitlines()[0].lstrip("# ").split(" ", 1)[1],
            "drafts": [d.strip() for d in meta["Draft"].split(",")], "repeats": int(meta["Repeats"]),
            "purpose": meta.get("Purpose", ""), "expected": meta.get("Expected", ""), "turns": turns,
            "depth": meta.get("Depth"), "output": meta.get("Output"), "log": meta.get("Log"),
        })
    return scenarios
