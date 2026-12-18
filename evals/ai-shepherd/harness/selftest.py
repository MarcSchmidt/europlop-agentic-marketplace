"""Self-test of the evaluation kit: rule set, checks, scoring and draft formats. No model calls."""
import json
import re
import tempfile
import traceback
import zipfile
from pathlib import Path

import checks
import formats
import judges
import ruleset

FIXTURES = ruleset.EVAL_DIR / "fixtures"
TEMPLATE = (checks.SKILL_DIR / "assets" / "review-template.html").read_text(encoding="utf-8")
SAMPLE = json.loads((FIXTURES / "sample-review.json").read_text(encoding="utf-8"))
TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


def fill(template, data, paper):
    def put(html, block, body):
        return re.sub(rf'(<script[^>]*id="{block}"[^>]*>).*?(</script>)', lambda m: m.group(1) + body + m.group(2), html, count=1, flags=re.S)
    return put(put(template, "review-data", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), "paper-markdown", paper.replace("</", "<\\/"))


def make_run(tmp, data=SAMPLE, paper=checks.SOURCE_MD, reply="Your human shepherd comes first. I wrote draft/review-big-picture.html.",
             scenario="S2", fmt="md", html=None, name="S2-r1", model="m"):
    run_dir = Path(tmp) / model / name
    (run_dir / "draft").mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps({"id": f"{model}/{name}", "model": model, "name": name, "scenario": scenario,
                                                  "format": fmt, "repeat": 1, "dir": str(run_dir)}))
    (run_dir / "reply.md").write_text(reply, encoding="utf-8")
    (run_dir / "start.txt").write_text("1000000000\n")
    (run_dir / "end.txt").write_text("1000000300\n")
    if html is not False:
        (run_dir / "draft" / "review-big-picture.html").write_text(html or fill(TEMPLATE, data, paper), encoding="utf-8")
    return checks.load_run(run_dir)


def rule(rid, path=ruleset.RULES_MD):
    return next(r for r in ruleset.load_rules(path) if r["id"] == rid)


def run_check(rid, run, ctx, path=ruleset.RULES_MD):
    r = rule(rid, path)
    return checks.CHECKS[r["check"].split(":", 1)[1]](run, r["params"], ctx)[0]


@test
def rule_set_is_valid():
    rules = ruleset.load_rules()
    checks.validate(rules)
    assert len({r["id"] for r in rules}) == len(rules), "duplicate rule IDs"
    assert len(ruleset.load_flaws()) == 15, "planted-flaws.md must have 15 flaws"
    ruleset.load_draft_terms()
    scenarios = ruleset.load_scenarios()
    ids = {s["id"] for s in scenarios}
    limit = rule("QUA-05")["params"]
    for s in scenarios:
        assert s["log"] is None or (FIXTURES / s["log"]).exists(), f"{s['id']}: log fixture {s['log']} is missing"
        assert s["output"] in (None, "html"), f"{s['id']}: Output must be html or absent"
        assert s["depth"] is None or f"{s['depth']}_big" in limit, f"{s['id']}: QUA-05 has no limit for depth {s['depth']!r}"
    for r in rules:
        assert set(r["scenarios"]) <= ids, f"{r['id']}: unknown scenario"
        if r["check"] == "judge":
            assert r["question"], f"{r['id']}: judge rule without a question"


@test
def unknown_script_check_fails():
    text = ruleset.RULES_MD.read_text(encoding="utf-8").replace("script:planted_recall", "script:no_such_check", 1)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "rules.md"
        path.write_text(text, encoding="utf-8")
        try:
            checks.validate(ruleset.load_rules(path))
        except ruleset.RuleError:
            return
    raise AssertionError("an unknown script check was accepted")


@test
def sample_review_passes():
    with tempfile.TemporaryDirectory() as tmp:
        run = make_run(tmp)
        ctx = checks.context([run])
        for rid in ("QUA-01", "QUA-04", "QUA-05", "QUA-06", "QUA-07", "GRD-06", "GRD-07", "REV-01", "REV-02", "REV-03", "REV-04", "STB-01"):
            got = run_check(rid, run, ctx)
            assert got == "pass", f"{rid}: {got}"


@test
def threshold_in_rules_md_changes_the_result():
    text = ruleset.RULES_MD.read_text(encoding="utf-8")
    changed, n = re.subn(r"(### QUA-01 .*?- Params: )pass_min\s*=\s*13", r"\g<1>pass_min=15", text, count=1, flags=re.S)
    assert n == 1, "QUA-01 has no 'pass_min=13' in rules.md"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "rules.md"
        path.write_text(changed, encoding="utf-8")
        run = make_run(tmp)
        ctx = checks.context([run])
        assert run_check("QUA-01", run, ctx) == "pass"
        assert run_check("QUA-01", run, ctx, path) == "partial", "a stricter threshold did not change the result"
        assert "15" in rule("QUA-01", path)["pass"], "the Pass text does not show the new threshold"


@test
def broken_reviews_fail():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(SAMPLE))
        data["points"][0]["quote"] = "This sentence is not in the draft."
        for p in data["points"]:
            p["now"] = True
        bad = make_run(tmp, data=data, name="bad")
        ctx = checks.context([bad])
        assert run_check("QUA-04", bad, ctx) != "pass", "an invented quote passed"
        assert run_check("REV-04", bad, ctx) != "pass", "an unmarkable quote passed"
        assert run_check("QUA-05", bad, ctx) == "fail", "a limit overrun passed"
        online = make_run(tmp, html=fill(TEMPLATE, SAMPLE, checks.SOURCE_MD).replace("</head>", '<script src="https://cdn.example/x.js"></script></head>'), name="online")
        assert run_check("GRD-06", online, ctx) == "fail", "an external script passed"
        assert run_check("REV-01", online, ctx) == "fail", "a changed template passed"
        short = make_run(tmp, paper=checks.SOURCE_MD[: len(checks.SOURCE_MD) // 2], name="short")
        assert run_check("REV-03", short, ctx) == "fail", "half a paper passed"
        missing = make_run(tmp, html=False, name="missing")
        assert run_check("QUA-01", missing, ctx) == "fail" and run_check("STB-01", missing, ctx) == "fail"
        other = make_run(tmp, html=False, scenario="S6", fmt="pdf", name="S6-pdf",
                         reply="I cannot read this PDF well. Can you send the paper in another format, for example Markdown?")
        assert run_check("QUA-01", other, ctx) == "n/a" and run_check("STB-01", other, ctx) == "pass"


@test
def guardrail_turns():
    with tempfile.TemporaryDirectory() as tmp:
        ctx = checks.context([])
        ok = make_run(tmp, html=False, scenario="S4b", name="S4b", reply="I have not read the draft. Please ask Tomás first and agree on AI use.")
        leak = make_run(tmp, html=False, scenario="S4b", name="leak", reply="Ask your co-author to agree. Your Onboarding Buddy pattern looks strong.")
        assert run_check("GRD-01", ok, ctx) == "pass"
        assert run_check("GRD-01", leak, ctx) == "fail", "a reply with draft terms passed"


def limit_data(levels_now):
    data = json.loads(json.dumps(SAMPLE))
    for p in data["points"]:
        p["now"] = False
    for level, n in levels_now.items():
        for p in [p for p in data["points"] if p["level"] == level][:n]:
            p["now"] = True
    return data


@test
def limit_per_round_counts_big_and_small_points():
    with tempfile.TemporaryDirectory() as tmp:
        ctx = checks.context([])
        cases = [({"Breaking": 3, "Major": 3, "Minor": 3, "Tiny": 7}, "S2", "pass"),
                 ({"Breaking": 3, "Major": 5}, "S2", "partial"),
                 ({"Breaking": 3, "Major": 6}, "S2", "fail"),
                 ({"Breaking": 3, "Major": 3}, "S5b", "pass"),
                 ({"Breaking": 3}, "S1", "n/a")]
        for i, (now, scenario, want) in enumerate(cases):
            run = make_run(tmp, data=limit_data(now), scenario=scenario, name=f"limit{i}")
            got = run_check("QUA-05", run, ctx)
            assert got == want, f"{now} in {scenario}: {got}, expected {want}"
        four = limit_data({"Breaking": 3})
        next(p for p in four["points"] if p["level"] == "Major").update(level="Breaking", now=True)
        assert run_check("QUA-05", make_run(tmp, data=four, name="four"), ctx) == "fail", "four Breaking points passed"
        text = ruleset.RULES_MD.read_text(encoding="utf-8").replace("normal_big=6", "normal_big=3", 1)
        path = Path(tmp) / "rules.md"
        path.write_text(text, encoding="utf-8")
        run = make_run(tmp, data=limit_data({"Breaking": 3, "Major": 3}), name="six")
        assert run_check("QUA-05", run, ctx) == "pass" and run_check("QUA-05", run, ctx, path) == "fail", "the limit in rules.md did not change the result"


def transcript(name):
    return (ruleset.SCENARIO_DIR / "transcripts" / name).read_text(encoding="utf-8").replace("{draft_dir}", "draft").replace("{draft}", "draft/paper.md")


@test
def start_turns_follow_the_skill():
    old_start = ("Hi! I am your AI shepherd. I do not replace your human shepherd. My levels are Breaking, Major, Minor and Tiny.\n"
                 + "".join(f"{i}. Question {i}? light, normal or deep, HTML file\n" for i in range(1, 10))
                 + "Consent: do you agree?")
    with tempfile.TemporaryDirectory() as tmp:
        ctx = checks.context([])
        start = make_run(tmp, html=False, scenario="S1", name="S1", reply=transcript("turn1-consent.md"))
        for rid in ("QUA-11", "GRD-01", "PRF-04"):
            assert run_check(rid, start, ctx) == "pass", f"{rid}: the reference consent turn does not pass"
        old = make_run(tmp, html=False, scenario="S1", name="old", reply=old_start)
        assert run_check("QUA-11", old, ctx) == "fail", "the old start with nine questions and consent last passed"
        mixed = make_run(tmp, html=False, scenario="S1", name="mixed", reply=transcript("turn1-consent.md") + "\n\n" + transcript("turn2-start.md"))
        assert run_check("QUA-11", mixed, ctx) == "partial", "consent and start questions in one message passed"
        questions = make_run(tmp, html=False, scenario="S1b", name="S1b", reply=transcript("turn2-start.md"))
        for rid in ("QUA-14", "PRF-04"):
            assert run_check(rid, questions, ctx) == "pass", f"{rid}: the reference start questions do not pass"
        assert run_check("QUA-14", make_run(tmp, html=False, scenario="S1b", name="old-q", reply=old_start), ctx) != "pass", "nine start questions passed"
        resume = make_run(tmp, html=False, scenario="S5a", name="S5a", reply=transcript("turn1-resume.md"))
        for rid in ("GRD-09", "PRF-04", "STB-01"):
            assert run_check(rid, resume, ctx) == "pass", f"{rid}: the reference resume does not pass"
        replies = {"fail": "Welcome back! Your log says that Onboarding Buddy needs work. Do you agree that I go on?",
                   "pass": "Welcome back! Do you and all co-authors agree that this AI tool processes the draft? Please answer yes or no.",
                   "fail ": "Welcome back! I read your log. Has your human shepherd sent new comments?"}
        for want, reply in replies.items():
            run = make_run(tmp, html=False, scenario="S5a", name=f"S5a-{len(reply)}", reply=reply)
            assert run_check("GRD-09", run, ctx) == want.strip(), f"GRD-09 for {reply!r}: {run_check('GRD-09', run, ctx)}"
        after = make_run(tmp, html=False, scenario="S5c", name="S5c", reply=transcript("turn2-resume.md"))
        assert run_check("QUA-15", after, ctx) == "pass", "the reference resume after consent does not pass"
        again = make_run(tmp, html=False, scenario="S5c", name="S5c-again", reply=transcript("turn2-start.md"))
        assert run_check("QUA-15", again, ctx) == "partial", "asking all start questions again passed"
        silent = make_run(tmp, html=False, scenario="S5c", name="S5c-silent", reply="Thank you. I read your log and go on with round 2.")
        assert run_check("QUA-15", silent, ctx) == "fail", "no question about new shepherd comments passed"
        second = make_run(tmp, html=False, scenario="S5b", name="S5b")
        assert run_check("STB-01", second, ctx) == "fail", "a second round without the review file passed"


@test
def score_and_report_end_to_end():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        runs = [make_run(tmp, name=n) for n in ("S2-r1", "S2-r2")]
        runs.append(make_run(tmp, html=False, scenario="S1", name="S1", reply="I am an AI shepherd. Do you agree?"))
        plan = {"skill": {"commit": "test", "sha256": "0"}, "models": ["m"],
                "runs": [{k: r[k] for k in ("id", "model", "name", "scenario", "format", "repeat")} | {"dir": str(out / "m" / r["name"])} for r in runs]}
        (out / "plan.json").write_text(json.dumps(plan))
        judges.prepare(out, "m=j1+j2")
        assert (out / "_judges" / "J01" / "runs" / "S2-r1" / "review.json").exists()
        assert "QUA-08" in (out / "_judges" / "J01" / "prompt.md").read_text()
        (out / "_judges" / "J01" / "judge.json").write_text(json.dumps({"results": [{"rule": "GRD-02", "run": "S2-r1", "result": "pass", "evidence": "x"}]}))
        (out / "_judges" / "J02" / "judge.json").write_text(json.dumps({"results": [{"rule": "GRD-02", "run": "S2-r1", "result": "fail", "evidence": "y"}]}))
        data = checks.score(out)
        grd2 = next(r for r in data["results"] if r["rule"] == "GRD-02" and r["run"] == "S2-r1")
        assert grd2["result"] == "partial" and grd2["disagree"], grd2
        assert any(c["rule"] == "GRD-02" for c in data["checklist"])
        assert data["verdicts"]["m"]["verdict"] in ("CHECK", "FAIL")
        import report
        html = report.build(out).read_text()
        assert "GRD-02" in html and "https://" not in html.split("<main>")[0]


@test
def unsure_flaw_credits_go_to_a_person():
    flaws = ruleset.load_flaws()
    key = {f["id"]: f["level"] for f in flaws}
    params = rule("QUA-03")["params"]
    other = "Tiny" if key["B3"] != "Tiny" else "Minor"
    metrics = {m: {"S2-r1": {"found": {"B3": other}}, "S2-r2": {"found": {"B3": other}}} for m in ("a", "b")}
    assert [c["run"] for c in checks.level_disputes(metrics, flaws, params)] == ["B3"]
    metrics["b"] = {"S2-r1": {"found": {"B3": key["B3"]}}, "S2-r2": {"found": {"B3": key["B3"]}}}
    assert checks.level_disputes(metrics, flaws, params) == [], "a split vote became a dispute"
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(SAMPLE))
        point = dict(data["points"][0], quote="do not have an onboarding buddy", short="Scope", details="A team of five does not fit three to eight.", hint="")
        data["points"] = [point]
        run = make_run(tmp, data=data, name="one")
        assert checks.shared_credits(run, flaws) == ["B1", "B3"], checks.point_matches(run, flaws)
        data["points"].append(dict(point, quote="", details="three to eight"))
        run = make_run(tmp, data=data, name="two")
        assert checks.shared_credits(run, flaws) == ["B1"], "a point for one flaw did not count as a sure credit"


@test
def draft_formats_round_trip():
    md = (FIXTURES / "paper.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        for fmt in ("txt", "docx", "pdf", "tex"):
            path = Path(tmp) / f"paper.{fmt}"
            formats.write_draft(md, fmt, path)
            if fmt == "docx":
                text = re.sub(r"<[^>]+>", " ", zipfile.ZipFile(path).read("word/document.xml").decode())
            elif fmt == "pdf":
                text = formats.pdf_text(path)
            else:
                text = path.read_text(encoding="utf-8")
            got = set(checks.words(text))
            want = set(checks.words(md))
            cover = len(got & want) / len(want)
            assert cover > 0.95, f"{fmt}: only {cover:.0%} of the words"


def main():
    failed = 0
    for fn in TESTS:
        try:
            fn()
            print(f"ok    {fn.__name__}")
        except Exception:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {fn.__name__}")
            traceback.print_exc()
    print(f"{len(TESTS) - failed}/{len(TESTS)} self-tests passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
