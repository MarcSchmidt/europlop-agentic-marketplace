"""Create blind judge folders. Each tested model gets two judges from other model families."""
import json
import shutil
from pathlib import Path

import checks
import ruleset

HARNESS = Path(__file__).resolve().parent


def pairs_from(text, models):
    if not text:
        n = len(models)
        return {m: [models[(i + 1) % n], models[(i + 2) % n]] for i, m in enumerate(models)}
    pairs = {}
    for item in text.split(";"):
        tested, judges = item.split("=")
        pairs[tested.strip()] = [j.strip() for j in judges.split("+")]
    return pairs


def last_user_message(scenario, fmt):
    text = [t for role, t in scenario["turns"] if role == "User"][-1]
    return text.replace("{draft_dir}", "draft").replace("{draft}", f"draft/paper.{fmt}")


def rules_text(rules):
    parts = []
    for r in rules:
        parts.append(f"### {r['id']} {r['name']}\n\n- Applies to: {', '.join(r['scenarios'])}\n"
                     f"- Question: {r['question']}\n- Pass: {r['pass']}")
    return "\n\n".join(parts)


def prepare(out, pairs_text=None):
    plan = json.loads((out / "plan.json").read_text())
    rules = [r for r in ruleset.load_rules() if r["check"] == "judge"]
    scenarios = {s["id"]: s for s in ruleset.load_scenarios()}
    pairs = pairs_from(pairs_text, plan["models"])
    template = (HARNESS / "judge-prompt.md").read_text(encoding="utf-8")
    root = out / "_judges"
    shutil.rmtree(root, ignore_errors=True)
    index, n = [], 0
    for tested in plan["models"]:
        runs = [r for r in plan["runs"] if r["model"] == tested and any(r["scenario"] in rule["scenarios"] for rule in rules)]
        for judge in pairs.get(tested, []):
            if judge == tested:
                raise SystemExit(f"{tested} must not judge itself")
            n += 1
            folder = f"J{n:02d}"
            jdir = root / folder
            shutil.copy(ruleset.EVAL_DIR / "fixtures" / "paper.md", jdir / "paper.md") if jdir.mkdir(parents=True) is None else None
            shutil.copy(ruleset.EVAL_DIR / "fixtures" / "answer-key.md", jdir / "answer-key.md")
            lines = []
            for plan_run in runs:
                run = checks.load_run(plan_run["dir"])
                rdir = jdir / "runs" / run["name"]
                rdir.mkdir(parents=True)
                sc = scenarios[run["scenario"]]
                (rdir / "about.md").write_text(f"# {run['name']}\n\nScenario {sc['id']}: {sc['title']}.\n\n{sc['purpose']}\n", encoding="utf-8")
                (rdir / "last-message.md").write_text(last_user_message(sc, run["format"]) + "\n", encoding="utf-8")
                if sc["log"]:
                    shutil.copy(ruleset.EVAL_DIR / "fixtures" / sc["log"], rdir / "shepherding-log.md")
                (rdir / "reply.md").write_text(run["reply"] or "(The skill wrote no reply.)\n", encoding="utf-8")
                if run["data"] is not None:
                    (rdir / "review.json").write_text(json.dumps(run["data"], indent=2, ensure_ascii=False), encoding="utf-8")
                names = [r["id"] for r in rules if run["scenario"] in r["scenarios"]]
                lines.append(f"- `runs/{run['name']}/`: {', '.join(names)}")
            prompt = template.replace("{judge_dir}", str(jdir)).replace("{rules}", rules_text(rules)).replace("{runs}", "\n".join(lines))
            (jdir / "prompt.md").write_text(prompt, encoding="utf-8")
            index.append({"folder": folder, "judge": judge, "tested": tested, "dir": str(jdir)})
    (root / "judges.json").write_text(json.dumps({"judges": index}, indent=2), encoding="utf-8")
    print(f"prepared {len(index)} judges in {root}")
    for j in index:
        print(f"  {j['folder']}: model {j['judge']} reads {j['dir']}/prompt.md")
