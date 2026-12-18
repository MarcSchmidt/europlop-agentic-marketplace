"""Command line of the ai-shepherd evaluation kit. Standard library only.

  python3 evals/ai-shepherd/harness/eval.py plan --models a,b,c --out DIR
  python3 evals/ai-shepherd/harness/eval.py judges --out DIR
  python3 evals/ai-shepherd/harness/eval.py score --out DIR
  python3 evals/ai-shepherd/harness/eval.py report --out DIR
  python3 evals/ai-shepherd/harness/eval.py selftest

See evals/ai-shepherd/README.md for the full workflow.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formats  # noqa: E402
import ruleset  # noqa: E402

HARNESS = Path(__file__).resolve().parent
EVAL_DIR = HARNESS.parent
REPO = EVAL_DIR.parent.parent
SKILL_DIR = REPO / "plugins" / "ai-shepherd" / "skills" / "ai-shepherd"
FIXTURES = EVAL_DIR / "fixtures"


def skill_version():
    digest = hashlib.sha256()
    for path in sorted(SKILL_DIR.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(SKILL_DIR).as_posix().encode() + b"\0" + path.read_bytes())
    try:
        commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", str(SKILL_DIR)], capture_output=True, text=True).stdout.strip()
    except OSError:
        commit, dirty = "unknown", ""
    return {"commit": commit + ("+changes" if dirty else ""), "sha256": digest.hexdigest()[:12]}


def conversation(turns, fmt):
    draft = f"draft/paper.{fmt}"
    parts = [f"[{role}]\n{text.replace('{draft_dir}', 'draft').replace('{draft}', draft)}" for role, text in turns]
    return "\n\n".join(parts)


def cmd_plan(args):
    out = Path(args.out).resolve()
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    only = set(args.only.split(",")) if args.only else None
    paper = (FIXTURES / "paper.md").read_text(encoding="utf-8")
    template = (HARNESS / "runner-prompt.md").read_text(encoding="utf-8")
    runs = []
    for model in models:
        for sc in ruleset.load_scenarios():
            if only and sc["id"] not in only:
                continue
            for fmt in sc["drafts"]:
                for rep in range(1, sc["repeats"] + 1):
                    name = sc["id"] + (f"-{fmt}" if len(sc["drafts"]) > 1 else "") + (f"-r{rep}" if sc["repeats"] > 1 else "")
                    run_dir = out / model / name
                    if run_dir.exists() and not args.force:
                        raise SystemExit(f"{run_dir} exists. Use --force to plan it again.")
                    shutil.rmtree(run_dir, ignore_errors=True)
                    shutil.copytree(SKILL_DIR, run_dir / "skill")
                    (run_dir / "draft").mkdir(parents=True)
                    formats.write_draft(paper, fmt, run_dir / "draft" / f"paper.{fmt}")
                    if sc["log"]:
                        shutil.copy(FIXTURES / sc["log"], run_dir / "draft" / "shepherding-log.md")
                    prompt = template.replace("{run_dir}", str(run_dir)).replace("{conversation}", conversation(sc["turns"], fmt))
                    (run_dir / "prompt.md").write_text(prompt, encoding="utf-8")
                    run = {"id": f"{model}/{name}", "model": model, "name": name, "scenario": sc["id"],
                           "format": fmt, "repeat": rep, "dir": str(run_dir)}
                    (run_dir / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
                    runs.append(run)
    plan_file = out / "plan.json"
    old = json.loads(plan_file.read_text()) if plan_file.exists() else {"runs": []}
    keep = [r for r in old["runs"] if r["id"] not in {n["id"] for n in runs}]
    plan = {"skill": skill_version(), "models": sorted(set(old.get("models", [])) | set(models), key=(old.get("models", []) + models).index),
            "runs": keep + runs}
    out.mkdir(parents=True, exist_ok=True)
    plan_file.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(f"planned {len(runs)} runs in {out} (skill {plan['skill']['commit']}, {plan['skill']['sha256']})")
    for r in runs:
        print(f"  {r['id']}: read {r['dir']}/prompt.md")


def cmd_judges(args):
    import judges
    judges.prepare(Path(args.out).resolve(), args.pairs)


def cmd_score(args):
    import checks
    checks.score(Path(args.out).resolve())


def cmd_report(args):
    import report
    report.build(Path(args.out).resolve())


def cmd_selftest(_args):
    import selftest
    sys.exit(selftest.main())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="create the run folders and the runner prompts")
    p.add_argument("--models", required=True, help="comma-separated model names")
    p.add_argument("--out", required=True, help="output folder, outside the repository or in evals/ai-shepherd/runs/")
    p.add_argument("--only", help="comma-separated scenario IDs, for example S1,S2")
    p.add_argument("--force", action="store_true", help="plan existing runs again (deletes their outputs)")
    p.set_defaults(func=cmd_plan)
    p = sub.add_parser("judges", help="create the judge prompts after the runs")
    p.add_argument("--out", required=True)
    p.add_argument("--pairs", help="tested=judge1+judge2;... (default: the next two models in the plan)")
    p.set_defaults(func=cmd_judges)
    p = sub.add_parser("score", help="apply the rules and write results.json")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_score)
    p = sub.add_parser("report", help="write report.html from results.json")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_report)
    p = sub.add_parser("selftest", help="check the rule set and the harness")
    p.set_defaults(func=cmd_selftest)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
