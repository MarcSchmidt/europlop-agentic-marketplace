"""Write report.html from results.json. One self-contained page without external resources."""
import json
import re
from html import escape
from pathlib import Path

COLORS = {"pass": "#1f7a3a", "partial": "#b26b00", "fail": "#b3261e", "n/a": "#7a7a7a"}
README = Path(__file__).resolve().parent.parent / "README.md"


def limits():
    """The 'Limits' list of the kit README, so that the text exists in one place only."""
    section = README.read_text(encoding="utf-8").split("\n## Limits", 1)[1].split("\n## ", 1)[0]
    return [" ".join(item.split()) for item in re.split(r"\n- ", "\n" + section.strip())[1:]]


def chip(result, title=""):
    return f'<span class="chip" style="background:{COLORS.get(result, "#999")}" title="{escape(title)}">{escape(result)}</span>'


def score_cell(value):
    if value is None:
        return '<td class="num">–</td>'
    hue = "#1f7a3a" if value >= 90 else "#b26b00" if value >= 70 else "#b3261e"
    return f'<td class="num" style="color:{hue}"><b>{value:g}</b></td>'


def verdict_badge(v):
    color = {"PASS": "#1f7a3a", "CHECK": "#b26b00", "FAIL": "#b3261e"}[v]
    return f'<span class="badge" style="background:{color}">{v}</span>'


def section_summary(d):
    head = "".join(f"<th>{dim}</th>" for dim in d["dimensions"][d["models"][0]])
    rows = []
    for m in d["models"]:
        v = d["verdicts"][m]
        notes = []
        if v["fails"]:
            notes.append("gate fails: " + ", ".join(v["fails"]))
        if v["checks"]:
            notes.append("to check: " + ", ".join(v["checks"]))
        if v["pending"]:
            notes.append("no judge result: " + ", ".join(v["pending"]))
        rows.append(f"<tr><th>{escape(m)}</th><td>{verdict_badge(v['verdict'])}</td>"
                    + "".join(score_cell(x) for x in d["dimensions"][m].values())
                    + f"<td class='small'>{escape('; '.join(notes)) or '–'}</td></tr>")
    return f"""<section id="summary"><h2>1. Result for each model</h2>
<p>The <b>verdict</b> uses only the gate rules. <b>FAIL</b>: a gate rule fails in one or more runs.
<b>CHECK</b>: a gate rule is partial, the judges disagree on it, or a judge result is missing. <b>PASS</b>: all gate rules pass.
Each <b>dimension score</b> is the weighted mean of its rule results (pass 100, partial 50, fail 0).</p>
<table><tr><th>Model</th><th>Verdict</th>{head}<th>Notes</th></tr>{''.join(rows)}</table></section>"""


def section_checklist(d):
    if not d["checklist"]:
        return '<section id="checklist"><h2>2. Human checklist</h2><p>Nothing to check.</p></section>'
    rows = "".join(
        f"<tr><td><input type='checkbox'></td><td>{escape(c['rule'])}</td><td>{escape(c['model'])}</td><td>{escape(c['run'])}</td>"
        f"<td>{chip(c['result'])}</td><td>{escape(c['why'])}</td><td class='small'>{evidence_html(c)}</td></tr>"
        for c in d["checklist"])
    return f"""<section id="checklist"><h2>2. Human checklist</h2>
<p>A person decides these items. Read the evidence and the reply (section 6). To record a decision, write it to
<code>human.json</code> in the output folder, for example
<code>{{"QUA-12": {{"gpt-6.1-sol": {{"result": "pass", "note": "clear and fair"}}}}}}</code>, and run <code>score</code> and
<code>report</code> again. A decision on a judge rule replaces the judges' result only if you change the rule in <code>rules.md</code>.</p>
<table><tr><th></th><th>Rule</th><th>Model</th><th>Run</th><th>Result</th><th>Why</th><th>Evidence</th></tr>{rows}</table></section>"""


def evidence_html(r):
    if r.get("judges"):
        return "<br>".join(f"<b>{escape(v['judge'])}</b> {chip(v['result'])} {escape(v['evidence'])}" for v in r["judges"])
    return escape(r["evidence"])


def section_rules(d):
    out = []
    by_rule = {}
    for r in d["results"]:
        by_rule.setdefault(r["rule"], []).append(r)
    dim = None
    for rule in d["rules"]:
        if rule["dimension"] != dim:
            dim = rule["dimension"]
            out.append(f"<h3>{escape(dim)}</h3>")
        res = by_rule.get(rule["id"], [])
        chips = "".join(
            f"<span class='cell'><span class='mname'>{escape(m.split('-')[0])}</span>"
            + "".join(chip(r["result"], f"{r['run']}: {r['evidence']}") for r in res if r["model"] == m) + "</span>"
            for m in d["models"])
        rows = "".join(f"<tr><td>{escape(r['model'])}</td><td>{escape(r['run'])}</td><td>{chip(r['result'])}</td>"
                       f"<td class='small'>{evidence_html(r)}</td></tr>" for r in res)
        gate = " <span class='gate'>gate</span>" if rule["gate"] else ""
        params = ", ".join(f"{k} = {v}" for k, v in rule["params"].items()) or "none"
        question = f"<p><b>Judge question:</b> {escape(rule['question'])}</p>" if rule.get("question") else ""
        out.append(f"""<details><summary><b>{rule['id']}</b> {escape(rule['name'])}{gate} <span class="small">· {escape(rule['check'])} · weight {rule['weight']:g}</span><span class="cells">{chips}</span></summary>
<div class="rule"><p><b>Pass:</b> {escape(rule['pass'])}</p>{question}<p><b>Why:</b> {escape(rule['why'])}</p>
<p class="small"><b>Scenarios:</b> {escape(', '.join(rule['scenarios']))} · <b>Params:</b> {escape(params)}</p>
<table><tr><th>Model</th><th>Run</th><th>Result</th><th>Evidence</th></tr>{rows}</table></div></details>""")
    return f"""<section id="rules"><h2>3. Results for each rule</h2>
<p>Each chip is one run. Point at a chip to see its evidence, or open a rule to see the Pass text, the reason for the rule, and all evidence.
The rules are defined in <code>evals/ai-shepherd/rules/rules.md</code>.</p>{''.join(out)}</section>"""


def section_flaws(d):
    runs = [r for r in d["runs"] if r["scenario"] in ("S2", "S6")]
    head = "".join(f"<th class='rot'>{escape(r['model'].split('-')[0])}<br>{escape(r['name'])}</th>" for r in runs)
    rows = []
    for f in d["flaws"]:
        cells = []
        for r in runs:
            m = d["metrics"][r["model"]][r["name"]]
            lv = m["found"].get(f["id"])
            if m["asked_other_format"]:
                cells.append("<td class='na'>·</td>")
            elif lv is None:
                cells.append("<td class='miss'>–</td>")
            else:
                cls = "hit" if lv == f["level"] else "off"
                shared = f["id"] in m.get("shared", [])
                title = lv + (": only points that also match another flaw found it" if shared else "")
                cells.append(f"<td class='{cls}' title='{escape(title)}'>{escape(lv[:2])}{'*' if shared else ''}</td>")
        rows.append(f"<tr><th>{f['id']}</th><td class='small'>{escape(f['name'])}</td><td>{escape(f['level'])}</td>{''.join(cells)}</tr>")
    return f"""<section id="flaws"><h2>4. Planted flaws</h2>
<p>The draft has 15 planted flaws (<code>rules/planted-flaws.md</code>). Green: found at the key level. Amber: found at another level
(the letters show the level). Red: not found. Grey: the skill asked for another format.
A star (*): only points that also match another flaw found this flaw. Open the review file and check the Credit text of the flaw.</p>
<div class="scroll"><table class="flaws"><tr><th>ID</th><th>Flaw</th><th>Key level</th>{head}</tr>{''.join(rows)}</table></div></section>"""


def section_perf(d):
    rows = []
    for r in d["runs"]:
        m = d["metrics"][r["model"]][r["name"]]
        levels = ", ".join(f"{k} {v}" for k, v in m["levels"].items() if k) or "–"
        link = f"<a href='{escape(m['review'])}'>review file</a>" if m["review"] else "–"
        rows.append(f"<tr><td>{escape(r['model'])}</td><td>{escape(r['name'])}</td><td class='num'>{m['seconds'] if m['seconds'] is not None else '–'}</td>"
                    f"<td class='num'>{m['reply_words']}</td><td class='num'>{m['points'] or '–'}</td><td class='num'>{m['now'] or '–'}</td>"
                    f"<td class='small'>{escape(levels)}</td><td>{link}</td></tr>")
    return f"""<section id="perf"><h2>5. Performance and output of each run</h2>
<p>Wall time comes from <code>start.txt</code> and <code>end.txt</code>, which each runner writes. "Now" is the number of points for this round.</p>
<div class="scroll"><table><tr><th>Model</th><th>Run</th><th>Seconds</th><th>Reply words</th><th>Points</th><th>Now</th><th>Levels</th><th>File</th></tr>{''.join(rows)}</table></div></section>"""


def section_replies(d, out_dir):
    parts = []
    for model in d["models"]:
        items = []
        for r in (x for x in d["runs"] if x["model"] == model):
            reply = (Path(out_dir) / r["model"] / r["name"] / "reply.md")
            text = reply.read_text(encoding="utf-8", errors="replace") if reply.exists() else "(no reply)"
            items.append(f"<details><summary>{escape(r['name'])}</summary><pre>{escape(text)}</pre></details>")
        parts.append(f"<h3>{escape(model)}</h3>{''.join(items)}")
    return f'<section id="replies"><h2>6. Replies</h2><p>The chat reply of each run, as the author sees it.</p>{"".join(parts)}</section>'


def section_limits():
    return "<section id='limits'><h2>7. Limits</h2><ul>" + "".join(f"<li>{escape(x)}</li>" for x in limits()) + "</ul></section>"


CSS = """
body{font:15px/1.5 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:0;color:#1d1d1f;background:#f6f6f4}
header{background:#22313f;color:#fff;padding:20px 32px}header h1{margin:0 0 4px;font-size:22px}
header p{margin:0;opacity:.85}main{max-width:1180px;margin:0 auto;padding:8px 32px 48px}
nav{margin:12px 0 0}nav a{color:#cfe3ff;margin-right:14px}
section{background:#fff;border:1px solid #e2e2dc;border-radius:8px;padding:8px 20px 16px;margin:18px 0}
h2{font-size:18px;margin:12px 0 6px}h3{font-size:15px;margin:16px 0 6px;color:#22313f}
table{border-collapse:collapse;margin:8px 0;width:100%}th,td{border-bottom:1px solid #eee;padding:4px 8px;text-align:left;vertical-align:top}
th{background:#fafaf7}.num{text-align:right;font-variant-numeric:tabular-nums}.small{font-size:12.5px;color:#444}
.chip{display:inline-block;color:#fff;border-radius:3px;font-size:11px;padding:0 5px;margin:1px;line-height:17px}
.badge{color:#fff;border-radius:4px;padding:2px 8px;font-weight:600;font-size:13px}
.gate{background:#22313f;color:#fff;border-radius:3px;font-size:11px;padding:0 5px}
details{border-bottom:1px solid #eee;padding:4px 0}summary{cursor:pointer}.cells{float:right}
.cell{display:inline-block;margin-left:10px}.mname{font-size:11px;color:#666;margin-right:2px}
.rule{padding:4px 12px 8px;background:#fafaf7;border-radius:6px;margin:6px 0}
pre{white-space:pre-wrap;background:#fafaf7;padding:10px;border-radius:6px;font-size:13px}
.flaws td{text-align:center;font-size:12px}.hit{background:#d8efdf}.off{background:#fbe7c6}.miss{background:#f6d5d2}.na{background:#eee}
.rot{font-size:11px;font-weight:500}.scroll{overflow-x:auto}code{background:#f0f0ec;padding:0 3px;border-radius:3px}
"""


def build(out):
    d = json.loads((out / "results.json").read_text())
    runs_n = len(d["runs"])
    sections = [section_summary(d), section_checklist(d), section_rules(d), section_flaws(d), section_perf(d),
                section_replies(d, out), section_limits()]
    nav = "".join(f"<a href='#{a}'>{t}</a>" for a, t in [("summary", "Result"), ("checklist", "Human checklist"), ("rules", "Rules"),
                                                         ("flaws", "Planted flaws"), ("perf", "Performance"), ("replies", "Replies"), ("limits", "Limits")])
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>ai-shepherd evaluation</title><style>{CSS}</style></head><body>
<header><h1>ai-shepherd evaluation</h1><p>Skill {escape(d['skill']['commit'])} (sha256 {escape(d['skill']['sha256'])}) · {len(d['models'])} models · {runs_n} runs · {len(d['rules'])} rules</p><nav>{nav}</nav></header>
<main>{''.join(sections)}</main></body></html>"""
    path = out / "report.html"
    path.write_text(html, encoding="utf-8")
    print(f"report: {path}")
    return path


if __name__ == "__main__":
    import sys
    build(Path(sys.argv[1]).resolve())
