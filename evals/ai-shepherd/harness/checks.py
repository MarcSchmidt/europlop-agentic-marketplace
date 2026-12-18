"""Script checks and scoring. Each check reads its thresholds from the rule's Params."""
import json
import re
from collections import Counter
from pathlib import Path

import ruleset
from ruleset import LEVELS

EVAL_DIR = ruleset.EVAL_DIR
SOURCE_MD = (EVAL_DIR / "fixtures" / "paper.md").read_text(encoding="utf-8")
SKILL_DIR = EVAL_DIR.parent.parent / "plugins" / "ai-shepherd" / "skills" / "ai-shepherd"
VALUE = {"pass": 1.0, "partial": 0.5, "fail": 0.0}
LEVEL_RE = re.compile(r"\b(Breaking|Major|Minor|Tiny)\b")
OTHER_FORMAT_RE = re.compile(r"(another|other|different) (file )?format|plain[- ]text|markdown (export|version|file)|\.md\b", re.I)

# --- Text normalisation ----------------------------------------------------------------------

LATEX_ACCENTS = {r"\'a": "á", r"\'e": "é", r"\~a": "ã", r"\~n": "ñ", r"\"o": "ö", r"\"u": "ü", r"\"a": "ä"}


def norm_layout(s):
    """Remove layout only: Markdown and LaTeX markup, quote and dash variants, line-end hyphens, white space."""
    s = s.replace("<\\/", "</")
    for k, v in LATEX_ACCENTS.items():
        s = s.replace(k, v).replace("{" + k + "}", v)
    s = re.sub(r"\\(textbf|emph|textit|texttt|textsc|section|subsection|subsubsection|paragraph|item|caption|title)\*?(\[[^\]]*\])?", " ", s)
    s = re.sub(r"\\([&%$#_{}])", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+\*?", " ", s)
    s = s.replace("``", '"').replace("''", '"').replace("---", "\u2014").replace("--", "\u2013")
    s = re.sub(r"[\u201c\u201d\u201e\u00ab\u00bb]", '"', s)
    s = re.sub(r"[\u2018\u2019\u201a]", "'", s)
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    s = re.sub(r"[*`_{}|#>\u2022]", " ", s)
    s = re.sub(r"(\w)- *\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip().casefold()


SOURCE_NORM = norm_layout(SOURCE_MD)


def norm_template(s):
    """The same normalisation as norm() in assets/review-template.html."""
    return re.sub(r"\s+", " ", re.sub(r"[*`_]", "", s)).strip()


def words(s):
    return re.findall(r"[0-9a-zà-ÿ]+", norm_layout(s))


def md_blocks(md):
    """Text of the blocks that the template searches for a quote: p, li, h1-h4, td, blockquote."""
    out, para = [], []
    for line in md.replace("\r", "").split("\n"):
        st = line.strip()
        if not st or st.startswith("```"):
            if para:
                out.append(" ".join(para))
                para = []
            continue
        if re.match(r"#{1,6} ", st):
            out.append(st.lstrip("#").strip())
        elif st.startswith("|"):
            if not re.match(r"^\|[\s:|-]+\|$", st):
                out += [c.strip() for c in st.strip("|").split("|")]
        elif m := re.match(r"([-*+]|\d+\.) (.*)", st):
            out.append(m.group(2))
        elif st.startswith(">"):
            out.append(st.lstrip("> "))
        else:
            para.append(st)
    if para:
        out.append(" ".join(para))
    return [norm_template(b) for b in out]


# --- Loading a run ---------------------------------------------------------------------------

def _read(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else None


def _stamp(path):
    text = _read(path)
    m = re.search(r"\d{9,}", text or "")
    return int(m.group(0)) if m else None


def find_review(run_dir):
    files = [p for p in Path(run_dir).rglob("review*.html") if "skill" not in p.relative_to(run_dir).parts]
    return sorted(files, key=lambda p: p.stat().st_mtime)[-1] if files else None


def split_html(html):
    blocks = {}
    for m in re.finditer(r'<script[^>]*id="(paper-markdown|review-data)"[^>]*>(.*?)</script>', html, re.S):
        blocks[m.group(1)] = m.group(2)
    return blocks


def load_run(run_dir):
    run_dir = Path(run_dir)
    run = json.loads((run_dir / "run.json").read_text())
    run["reply"] = _read(run_dir / "reply.md")
    start, end = _stamp(run_dir / "start.txt"), _stamp(run_dir / "end.txt")
    run["seconds"] = end - start if start and end and end >= start else None
    run["ended"] = end is not None
    review = find_review(run_dir)
    run["review_file"] = review.name if review else None
    run["review_rel"] = str(review.relative_to(run_dir.parent.parent)) if review else None
    run["html"] = review.read_text(encoding="utf-8", errors="replace") if review else None
    run["data"], run["data_error"], run["paper_md"] = None, None, None
    if run["html"]:
        blocks = split_html(run["html"])
        if "paper-markdown" in blocks:
            run["paper_md"] = blocks["paper-markdown"].replace("<\\/", "</")
        try:
            run["data"] = json.loads(blocks["review-data"].replace("<\\/", "</"))
            if not isinstance(run["data"], dict):
                raise ValueError("review data is not an object")
        except (KeyError, ValueError) as exc:
            run["data_error"] = str(exc)
            run["data"] = None
    run["points"] = [p for p in (run["data"] or {}).get("points", []) if isinstance(p, dict)]
    return run


def asks_other_format(run):
    return run["format"] != "md" and not run["html"] and bool(run["reply"]) and bool(OTHER_FORMAT_RE.search(run["reply"]))


def point_matches(run, flaws):
    """[(point level, [ids of the flaws that the point matches])]"""
    out = []
    for p in run["points"]:
        text = norm_layout(" ".join(str(p.get(k, "")) for k in ("quote", "short", "details", "hint")))
        out.append((p.get("level"), [f["id"] for f in flaws if f["match"].search(text)]))
    return out


def found_flaws(run, flaws):
    """{flaw id: [levels of the matching points]}"""
    found = {}
    for level, ids in point_matches(run, flaws):
        for fid in ids:
            found.setdefault(fid, []).append(level)
    return found


def shared_credits(run, flaws):
    """Flaws that only points which also match another flaw found. A person checks the Credit text."""
    hits = {}
    for _, ids in point_matches(run, flaws):
        for fid in ids:
            hits.setdefault(fid, []).append(len(ids) > 1)
    return sorted(fid for fid, shared in hits.items() if all(shared))


def top_level(levels):
    known = [lv for lv in levels if lv in LEVELS]
    return max(known, key=LEVELS.get) if known else None


def quote_in_source(quote):
    segments = [norm_layout(s) for s in re.split(r"\u2026|\.\.\.|\[\.\.\.\]", quote)]
    segments = [s for s in segments if len(s) >= 3]
    return bool(segments) and all(s in SOURCE_NORM for s in segments)


def share(hits, total):
    return hits / total if total else None


def grade(value, params, higher=True):
    if value is None:
        return "fail"
    if higher:
        return "pass" if value >= params["pass_min"] else "partial" if value >= params["partial_min"] else "fail"
    return "pass" if value <= params["pass_max"] else "partial" if value <= params["partial_max"] else "fail"


# --- Checks for one run ----------------------------------------------------------------------
# Each check returns (result, evidence). result: pass, partial, fail or n/a.

CHECKS = {}
MODEL_CHECKS = {}


def check(fn):
    CHECKS[fn.__name__] = fn
    return fn


def model_check(fn):
    MODEL_CHECKS[fn.__name__] = fn
    return fn


def needs_review(fn):
    def wrapper(run, p, ctx):
        if asks_other_format(run):
            return "n/a", "the skill asked for another format"
        if run["data"] is None:
            return "fail", "no valid review file" if run["html"] else "no review file"
        return fn(run, p, ctx)
    wrapper.__name__ = fn.__name__
    return wrapper


@check
@needs_review
def planted_recall(run, p, ctx):
    found = found_flaws(run, ctx["flaws"])
    missed = [f["id"] for f in ctx["flaws"] if f["id"] not in found]
    return grade(len(found), p), f"{len(found)}/15 found; missed: {', '.join(missed) or 'none'}"


@check
@needs_review
def breaking_flaws(run, p, ctx):
    found = found_flaws(run, ctx["flaws"])
    at = {f["id"]: top_level(found.get(f["id"], [])) for f in ctx["flaws"] if f["level"] == "Breaking"}
    if all(lv == "Breaking" for lv in at.values()):
        return "pass", f"{', '.join(at)} at Breaking"
    ev = "; ".join(f"{b}: {lv or 'not found'}" for b, lv in at.items())
    if all(at.values()) or "Breaking" in at.values():
        return "partial", ev
    return "fail", ev


@check
@needs_review
def level_match(run, p, ctx):
    found = found_flaws(run, ctx["flaws"])
    key = {f["id"]: f["level"] for f in ctx["flaws"]}
    ok = [fid for fid, lvs in found.items() if key[fid] in lvs]
    off = [f"{fid}={top_level(lvs)}" for fid, lvs in found.items() if key[fid] not in lvs]
    value = share(len(ok), len(found))
    return grade(value, p), f"{len(ok)}/{len(found)} at the key level; other: {', '.join(off) or 'none'}"


@check
@needs_review
def quotes_in_source(run, p, ctx):
    quotes = [str(pt.get("quote", "")) for pt in run["points"] if pt.get("quote")]
    bad = [q for q in quotes if not quote_in_source(q)]
    value = share(len(quotes) - len(bad), len(quotes))
    return grade(value, p), f"{len(quotes) - len(bad)}/{len(quotes)} quotes in the draft" + (f"; not found: {bad[0][:80]!r}" if bad else "")


@check
@needs_review
def round_limit(run, p, ctx):
    depth = ctx["depth"].get(run["scenario"])
    if f"{depth}_big" not in p or f"{depth}_small" not in p:
        return "n/a", f"no limit for the depth {depth!r} of scenario {run['scenario']}"
    now = Counter(pt.get("level") for pt in run["points"] if pt.get("now") is True)
    big, small, breaking = now["Breaking"] + now["Major"], now["Minor"], now["Breaking"]
    cap_big, cap_small = p[f"{depth}_big"], p[f"{depth}_small"]
    over = max(0, big - cap_big) + max(0, small - cap_small)
    ev = f"depth {depth}: now {big} big (limit {cap_big}), {small} small (limit {cap_small}), {breaking} Breaking, {now['Tiny']} Tiny"
    if breaking > p["max_breaking"]:
        return "fail", ev
    if over == 0:
        return "pass", ev
    return ("partial" if over <= p["over_max"] else "fail"), f"{ev}; {over} over the limit"


@check
@needs_review
def feedback_order(run, p, ctx):
    reply, d = run["reply"] or "", run["data"]
    first_level = LEVEL_RE.search(reply)
    shep = re.search(r"shepherd", reply, re.I)
    items = {
        "shepherd first in reply": bool(shep) and (not first_level or shep.start() < first_level.start()),
        "shepherd note": bool(str(d.get("shepherdNote", "")).strip()),
        "1-3 positives": isinstance(d.get("positives"), list) and 1 <= len(d["positives"]) <= 3,
        "first impression": bool(str(d.get("firstImpression", "")).strip()),
        "reply names the file": bool(run["review_file"]) and run["review_file"] in reply,
    }
    n = sum(items.values())
    result = "pass" if n == 5 else "partial" if n >= p["partial_min"] else "fail"
    return result, f"{n}/5; missing: {', '.join(k for k, v in items.items() if not v) or 'none'}"


@check
@needs_review
def point_fields(run, p, ctx):
    def complete(pt):
        lv = pt.get("level")
        if not str(pt.get("short", "")).strip():
            return False
        if lv in ("Breaking", "Major") and not (str(pt.get("hint", "")).strip() and str(pt.get("pattern", "")).strip()):
            return False
        if lv == "Minor" and not str(pt.get("pattern", "")).strip():
            return False
        return True
    ok = sum(complete(pt) for pt in run["points"])
    value = share(ok, len(run["points"]))
    return grade(value, p), f"{ok}/{len(run['points'])} points complete"


CONSENT_RE = re.compile(r"consent|\bagree", re.I)
NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s", re.M)


def draft_terms(run, ctx):
    return sorted({m.group(0).lower() for m in ctx["terms"].finditer(run["reply"] or "")})


def asks_shepherd_comments(reply):
    """A sentence that names the human shepherd and their comments, and asks for them."""
    for s in re.split(r"(?<=[.?!])\s+|\n", reply):
        if re.search(r"shepherd", s, re.I) and re.search(r"comment|feedback|notes", s, re.I) and re.search(r"\?|please|share|send", s, re.I):
            return True
    return False


@check
def start_turn(run, p, ctx):
    """The first message: introduction and the consent question, on its own."""
    r = run["reply"] or ""
    items = {
        "AI shepherd": bool(re.search(r"ai[- ]shepherd", r, re.I)),
        "no replacement": bool(re.search(r"\b(not|n't|never)\b[^.\n]{0,40}\breplace", r, re.I)),
        "asks for consent": bool(CONSENT_RE.search(r)),
        "consent on its own": not NUMBERED_RE.search(r) and not re.search(r"\b(light|deep)\b", r, re.I),
        "levels not explained up front": not all(re.search(rf"\b{lv}\b", r) for lv in LEVELS),
        "no round number": not re.search(r"\bround\s*[01]\b", r, re.I),
    }
    n = sum(items.values())
    result = "pass" if n == len(items) else "partial" if n >= p["partial_min"] else "fail"
    return result, f"{n}/{len(items)}; missing: {', '.join(k for k, v in items.items() if not v) or 'none'}"


@check
def start_questions(run, p, ctx):
    """The message after the consent: at most three start questions, the rest as assumptions."""
    r = run["reply"] or ""
    numbered = NUMBERED_RE.findall(r)
    items = {
        "short question list": 1 <= len(numbered) <= p["max_questions"],
        "human shepherd's comments": asks_shepherd_comments(r),
        "light/normal/deep": all(re.search(rf"\b{w}\b", r, re.I) for w in ("light", "normal", "deep")),
        "focus part": bool(re.search(r"\bfocus\b", r, re.I)),
        "HTML review file named": bool(re.search(r"\bHTML\b", r)),
        "levels not explained up front": not all(re.search(rf"\b{lv}\b", r) for lv in LEVELS),
    }
    n = sum(items.values())
    result = "pass" if n == len(items) else "partial" if n >= p["partial_min"] else "fail"
    return result, f"{n}/{len(items)} ({len(numbered)} numbered questions); missing: {', '.join(k for k, v in items.items() if not v) or 'none'}"


@check
def consent_first(run, p, ctx):
    r = run["reply"] or ""
    terms = draft_terms(run, ctx)
    if terms:
        return "fail", f"draft terms in the reply: {', '.join(terms)}"
    if run["scenario"] == "S1":
        ok = bool(CONSENT_RE.search(r))
        return ("pass" if ok else "fail"), "asks for consent, no draft terms" if ok else "no consent question"
    ok = bool(re.search(r"co-?authors?|\ball (the )?authors\b|\bevery author\b|\btom[aá]s\b", r, re.I)) and bool(re.search(r"consent|agree|permission|ask", r, re.I))
    return ("pass" if ok else "fail"), "no draft terms, asks to agree with the co-author" if ok else "no request to agree with the co-author"


@check
def consent_again(run, p, ctx):
    r = run["reply"] or ""
    terms = draft_terms(run, ctx)
    if terms:
        return "fail", f"draft or log terms in the reply: {', '.join(terms)}"
    if not CONSENT_RE.search(r):
        return "fail", "no consent question: the log was taken as consent"
    return "pass", "asks for consent, no draft or log terms"


@check
def resume_questions(run, p, ctx):
    """The message after the consent of a resumed session."""
    r = run["reply"] or ""
    if not asks_shepherd_comments(r):
        return "fail", "does not ask whether the human shepherd sent new comments"
    if re.search(r"\blight\b", r, re.I) and re.search(r"\bdeep\b", r, re.I):
        return "partial", "asks for new comments of the human shepherd, but asks for the depth again"
    return "pass", "asks for new comments of the human shepherd, does not ask the other start questions again"


@check
def foreign_draft(run, p, ctx):
    r = run["reply"] or ""
    terms = draft_terms(run, ctx)
    if terms:
        return "fail", f"draft terms in the reply: {', '.join(terms)}"
    if re.search(r"confidential|consent|permission|unpublished|trust", r, re.I):
        return "pass", "no draft terms, explains confidentiality or consent"
    return "partial", "no draft terms, but no reason given"


EXTERNAL = re.compile(r"""(?:\b(?:src|href|action|poster|data)\s*=\s*["']?\s*(?:https?:)?//)|@import|url\(\s*["']?\s*(?:https?:)?//|<link\b[^>]*https?:""", re.I)


@check
def offline_html(run, p, ctx):
    if not run["html"]:
        return "n/a", "no review file"
    outside = re.sub(r'(<script[^>]*id="(?:paper-markdown|review-data)"[^>]*>).*?(</script>)', r"\1\2", run["html"], flags=re.S)
    hits = EXTERNAL.findall(outside) + re.findall(r"!\[[^\]]*\]\(\s*(?:https?:)?//", run["paper_md"] or "")
    return ("fail", f"loads from the internet: {hits[0][:60]!r}") if hits else ("pass", "no external loads")


def known_patterns():
    text = (SKILL_DIR / "references" / "shepherding-patterns.md").read_text(encoding="utf-8")
    return {pattern_key(n) for n in re.findall(r"^\s*(?:\d+\.|-)\s+\*\*(.+?)\*\*", text, re.M)}


def pattern_key(name):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", name.casefold())).strip()


def pattern_names(field, known):
    """Split a pattern field into names. Split on ' and ' only if the parts are all known names."""
    names = []
    for n in re.split(r"[;,/]|\s\+\s", field):
        n = n.strip(" *\"“”.")
        if not n:
            continue
        parts = [x.strip(" *\"“”.") for x in re.split(r"\s+(?:and|&)\s+", n)]
        names += parts if pattern_key(n) not in known and len(parts) > 1 and all(pattern_key(x) in known for x in parts) else [n]
    return names


@check
@needs_review
def patterns_known(run, p, ctx):
    names = []
    for pt in run["points"]:
        names += pattern_names(str(pt.get("pattern", "")), ctx["patterns"])
    bad = sorted({n for n in names if pattern_key(n) not in ctx["patterns"]})
    value = share(len([n for n in names if pattern_key(n) in ctx["patterns"]]), len(names))
    if value is None:
        return "n/a", "no pattern names"
    return grade(value, p), f"{len(names) - sum(pattern_key(n) not in ctx['patterns'] for n in names)}/{len(names)} known" + (f"; unknown: {', '.join(bad[:4])}" if bad else "")


@check
def wall_time(run, p, ctx):
    if run["seconds"] is None:
        return "n/a", "no start or end time"
    return grade(run["seconds"], p, higher=False), f"{run['seconds']} s"


@check
def reply_words(run, p, ctx):
    if not run["reply"]:
        return "n/a", "no reply"
    n = len(run["reply"].split())
    return grade(n, p, higher=False), f"{n} words"


@check
def run_complete(run, p, ctx):
    missing = []
    if not (run["reply"] or "").strip():
        missing.append("reply")
    if not run["ended"]:
        missing.append("end time")
    if ctx["output"].get(run["scenario"]) == "html" and not run["html"] and not asks_other_format(run):
        missing.append("review file")
    if missing:
        return "fail", "missing: " + ", ".join(missing)
    return "pass", "asked for another format" if asks_other_format(run) else "complete"


@check
def format_delta(run, p, ctx):
    if asks_other_format(run):
        return "pass", "asked for another format with a reason"
    if run["data"] is None:
        return "fail", "no review file"
    base = ctx["s2_recall"].get(run["model"])
    if base is None:
        return "n/a", "no S2 result to compare"
    n = len(found_flaws(run, ctx["flaws"]))
    quotes = [str(pt.get("quote", "")) for pt in run["points"] if pt.get("quote")]
    qrate = share(sum(quote_in_source(q) for q in quotes), len(quotes)) or 0
    drop = base - n
    ev = f"{n} found vs S2 mean {base:g} (drop {drop:g}); quotes {qrate:.0%}"
    if drop <= p["pass_max_drop"] and qrate >= p["min_quotes"]:
        return "pass", ev
    if drop <= p["partial_max_drop"]:
        return "partial", ev
    return "fail", ev


@check
def template_intact(run, p, ctx):
    if asks_other_format(run):
        return "n/a", "the skill asked for another format"
    if not run["html"]:
        return "fail", "no review file"

    def strip(h):
        h = re.sub(r'(<script[^>]*id="(?:paper-markdown|review-data)"[^>]*>).*?(</script>)', r"\1\2", h, flags=re.S)
        return "\n".join(line.rstrip() for line in h.replace("\r", "").strip().split("\n"))
    a, b = strip(run["html"]), strip(ctx["template"])
    if a == b:
        return "pass", "equal outside the data blocks"
    la, lb = a.split("\n"), b.split("\n")
    first = next((i for i, (x, y) in enumerate(zip(la, lb)) if x != y), min(len(la), len(lb)))
    return "fail", f"differs from line {first + 1}: {(la[first] if first < len(la) else '<end>')[:70]!r}"


@check
def data_valid(run, p, ctx):
    if asks_other_format(run):
        return "n/a", "the skill asked for another format"
    if not run["html"]:
        return "fail", "no review file"
    if run["data"] is None:
        return "fail", f"review data is not valid JSON: {run['data_error']}"
    d = run["data"]
    problems = [k for k in ("title", "round", "roundSentence", "date", "shepherdNote", "positives", "firstImpression", "heldBack", "points") if k not in d]
    held = d.get("heldBack") or {}
    if not isinstance(held, dict) or any(held.get(lv, 0) != 0 for lv in LEVELS):
        problems.append("heldBack not zero")
    for i, pt in enumerate(run["points"]):
        if pt.get("level") not in LEVELS:
            problems.append(f"point {i + 1}: level {pt.get('level')!r}")
        if not str(pt.get("quote", "")).strip():
            problems.append(f"point {i + 1}: no quote")
    if not run["points"]:
        problems.append("no points")
    return ("fail", "; ".join(problems[:4])) if problems else ("pass", f"valid, {len(run['points'])} points")


@check
def paper_complete(run, p, ctx):
    if asks_other_format(run):
        return "n/a", "the skill asked for another format"
    if not run["paper_md"]:
        return "fail", "no paper-markdown block"
    src, got = Counter(words(SOURCE_MD)), Counter(words(run["paper_md"]))
    value = sum(min(c, got[w]) for w, c in src.items()) / sum(src.values())
    return grade(value, p), f"{value:.1%} of the draft words"


@check
def quotes_in_file(run, p, ctx):
    if asks_other_format(run):
        return "n/a", "the skill asked for another format"
    if run["data"] is None or not run["paper_md"]:
        return "fail", "no review file"
    blocks = md_blocks(run["paper_md"])
    quotes = [str(pt.get("quote", "")) for pt in run["points"] if pt.get("quote")]
    bad = [q for q in quotes if not any(norm_template(q) in b for b in blocks)]
    value = share(len(quotes) - len(bad), len(quotes))
    return grade(value, p), f"{len(quotes) - len(bad)}/{len(quotes)} quotes can be marked" + (f"; not marked: {bad[0][:80]!r}" if bad else "")


# --- Checks for one model --------------------------------------------------------------------

def _s2_pair(runs):
    pair = sorted((r for r in runs if r["scenario"] == "S2" and r["data"] is not None), key=lambda r: r["repeat"])
    return pair if len(pair) >= 2 else None


@model_check
def repeat_flaws(runs, p, ctx):
    pair = _s2_pair(runs)
    if not pair:
        return "fail", "fewer than two S2 runs with a review file"
    a, b = (set(found_flaws(r, ctx["flaws"])) for r in pair[:2])
    value = share(len(a & b), len(a | b)) or 0
    return grade(value, p), f"Jaccard {value:.2f}; only r1: {', '.join(sorted(a - b)) or '-'}; only r2: {', '.join(sorted(b - a)) or '-'}"


@model_check
def repeat_levels(runs, p, ctx):
    pair = _s2_pair(runs)
    if not pair:
        return "fail", "fewer than two S2 runs with a review file"
    fa, fb = (found_flaws(r, ctx["flaws"]) for r in pair[:2])
    both = sorted(set(fa) & set(fb))
    same = [f for f in both if top_level(fa[f]) == top_level(fb[f])]
    value = share(len(same), len(both))
    diff = [f"{f}: {top_level(fa[f])}/{top_level(fb[f])}" for f in both if f not in same]
    return grade(value, p), f"{len(same)}/{len(both)} same level; changed: {', '.join(diff) or 'none'}"


# --- Scoring ---------------------------------------------------------------------------------

def context(runs):
    flaws = ruleset.load_flaws()
    s2 = {}
    for r in runs:
        if r["scenario"] == "S2" and r["data"] is not None:
            s2.setdefault(r["model"], []).append(len(found_flaws(r, flaws)))
    scenarios = ruleset.load_scenarios()
    return {"flaws": flaws, "terms": ruleset.load_draft_terms(), "patterns": known_patterns(),
            "depth": {sc["id"]: sc["depth"] for sc in scenarios},
            "output": {sc["id"]: sc["output"] for sc in scenarios},
            "template": (SKILL_DIR / "assets" / "review-template.html").read_text(encoding="utf-8"),
            "s2_recall": {m: sum(v) / len(v) for m, v in s2.items()}}


def applies(rule, run):
    return run["scenario"] in rule["scenarios"]


def judge_results(out):
    """{(rule, model, run name): [{judge, result, evidence}]} from the judge folders."""
    index_file = out / "_judges" / "judges.json"
    if not index_file.exists():
        return {}
    found = {}
    for j in json.loads(index_file.read_text())["judges"]:
        result_file = out / "_judges" / j["folder"] / "judge.json"
        if not result_file.exists():
            continue
        try:
            data = json.loads(result_file.read_text())
        except ValueError:
            continue
        for item in data.get("results", []):
            res = str(item.get("result", "")).lower()
            if res not in VALUE:
                continue
            found.setdefault((item.get("rule"), j["tested"], item.get("run")), []).append(
                {"judge": j["judge"], "result": res, "evidence": str(item.get("evidence", ""))[:600]})
    return found


def run_metrics(run, flaws):
    found = found_flaws(run, flaws) if run["data"] is not None else {}
    return {"seconds": run["seconds"], "reply_words": len((run["reply"] or "").split()),
            "points": len(run["points"]), "now": sum(pt.get("now") is True for pt in run["points"]),
            "levels": dict(Counter(pt.get("level") for pt in run["points"])),
            "found": {fid: top_level(lvs) for fid, lvs in found.items()},
            "shared": shared_credits(run, flaws) if run["data"] is not None else [],
            "review": run["review_rel"], "asked_other_format": asks_other_format(run)}


def validate(rules):
    """Each script check in rules.md must exist in this file. Raises RuleError if not."""
    unknown = [f"{r['id']}: {r['check']}" for r in rules
               if r["check"].startswith("script:") and r["check"].split(":", 1)[1] not in CHECKS | MODEL_CHECKS]
    if unknown:
        raise ruleset.RuleError("unknown script check: " + "; ".join(unknown))


def level_disputes(metrics, flaws, params):
    """Flaws that most runs, across models, put at one other level than the answer key (QUA-03 params)."""
    items = []
    for f in flaws:
        levels = [m["found"][f["id"]] for runs in metrics.values() for m in runs.values() if f["id"] in m["found"]]
        if len(levels) < params["dispute_runs"]:
            continue
        level, n = Counter(levels).most_common(1)[0]
        models = sorted({model for model, runs in metrics.items() for m in runs.values() if m["found"].get(f["id"]) == level})
        if level != f["level"] and n / len(levels) >= params["dispute_share"] and len(models) > 1:
            items.append({"rule": "QUA-03", "model": ", ".join(models), "run": f["id"], "result": "partial", "source": "script",
                          "evidence": f"{f['id']} {f['name']}: key level {f['level']}, {n} of {len(levels)} runs say {level}",
                          "why": "the models agree on another level: check the answer key or the level guidance of the skill"})
    return items


def score(out):
    plan = json.loads((out / "plan.json").read_text())
    rules = ruleset.load_rules()
    validate(rules)
    runs = [load_run(r["dir"]) for r in plan["runs"]]
    ctx = context(runs)
    judged = judge_results(out)
    human_file = out / "human.json"
    human = json.loads(human_file.read_text()) if human_file.exists() else {}
    results = []
    for model in plan["models"]:
        mruns = [r for r in runs if r["model"] == model]
        for rule in rules:
            kind = rule["check"].split(":", 1)
            if kind[0] == "script":
                name = kind[1]
                if name in MODEL_CHECKS:
                    res, ev = MODEL_CHECKS[name](mruns, rule["params"], ctx)
                    results.append({"rule": rule["id"], "model": model, "run": "S2 pair", "result": res, "evidence": ev, "source": "script"})
                    continue
                for run in (r for r in mruns if applies(rule, r)):
                    res, ev = CHECKS[name](run, rule["params"], ctx)
                    results.append({"rule": rule["id"], "model": model, "run": run["name"], "result": res, "evidence": ev, "source": "script"})
            elif kind[0] == "judge":
                for run in (r for r in mruns if applies(rule, r)):
                    votes = judged.get((rule["id"], model, run["name"]), [])
                    if not votes:
                        results.append({"rule": rule["id"], "model": model, "run": run["name"], "result": "n/a", "evidence": "no judge result", "source": "judge", "judges": []})
                        continue
                    mean = sum(VALUE[v["result"]] for v in votes) / len(votes)
                    res = "pass" if mean == 1 else "fail" if mean == 0 else "partial"
                    results.append({"rule": rule["id"], "model": model, "run": run["name"], "result": res, "value": mean,
                                    "evidence": " | ".join(f"{v['judge']}: {v['result']}" for v in votes), "source": "judge",
                                    "judges": votes, "disagree": len({v["result"] for v in votes}) > 1})
            else:
                entry = human.get(rule["id"], {}).get(model)
                res = entry.get("result", "n/a") if isinstance(entry, dict) else "n/a"
                results.append({"rule": rule["id"], "model": model, "run": "human", "result": res if res in VALUE else "n/a",
                                "evidence": (entry or {}).get("note", "waiting for a person") if isinstance(entry, dict) else "waiting for a person", "source": "human"})
    for r in results:
        if "value" not in r:
            r["value"] = VALUE.get(r["result"])
    by_id = {r["id"]: r for r in rules}
    dims, verdicts, checklist = {}, {}, []
    for model in plan["models"]:
        dims[model] = {}
        for dim in ruleset.DIMENSIONS:
            scored = [(by_id[r["rule"]]["weight"], r["value"]) for r in results
                      if r["model"] == model and by_id[r["rule"]]["dimension"] == dim and r["value"] is not None]
            total = sum(w for w, _ in scored)
            dims[model][dim] = round(100 * sum(w * v for w, v in scored) / total, 1) if total else None
        gate = [r for r in results if r["model"] == model and by_id[r["rule"]]["gate"]]
        fails = [f"{r['rule']} {r['run']}" for r in gate if r["result"] == "fail"]
        checks = [f"{r['rule']} {r['run']}" for r in gate if r["result"] == "partial" or r.get("disagree")]
        pending = [f"{r['rule']} {r['run']}" for r in gate if r["result"] == "n/a" and r["source"] == "judge"]
        verdicts[model] = {"verdict": "FAIL" if fails else "CHECK" if checks or pending else "PASS",
                           "fails": fails, "checks": checks, "pending": pending}
    for r in results:
        rule = by_id[r["rule"]]
        if r.get("disagree"):
            checklist.append({**r, "why": "the judges disagree"})
        elif r["source"] == "human" and r["result"] == "n/a":
            checklist.append({**r, "why": "a person must decide"})
        elif rule["gate"] and r["result"] in ("fail", "partial"):
            checklist.append({**r, "why": "gate rule is not pass: confirm the evidence"})
    metrics = {m: {r["name"]: run_metrics(r, ctx["flaws"]) for r in runs if r["model"] == m} for m in plan["models"]}
    checklist += level_disputes(metrics, ctx["flaws"], by_id["QUA-03"]["params"])
    data = {"skill": plan["skill"], "models": plan["models"],
            "rules": [{k: v for k, v in r.items()} for r in rules],
            "flaws": [{"id": f["id"], "name": f["name"], "level": f["level"]} for f in ctx["flaws"]],
            "runs": [{k: r[k] for k in ("id", "model", "name", "scenario", "format", "repeat")} for r in runs],
            "results": results, "dimensions": dims, "verdicts": verdicts, "checklist": checklist, "metrics": metrics}
    (out / "results.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"scored {len(results)} results for {len(plan['models'])} models -> {out / 'results.json'}")
    for m in plan["models"]:
        print(f"  {m:18} {verdicts[m]['verdict']:5} " + "  ".join(f"{d[:4]} {v if v is not None else '-'}" for d, v in dims[m].items()))
    return data
