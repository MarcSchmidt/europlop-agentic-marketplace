# Evaluation kit for the ai-shepherd skill

This kit tests the [ai-shepherd](../../plugins/ai-shepherd/README.md) skill with several AI models.
Each run is a fresh AI agent that gets the skill, a draft and a fixed chat history. The kit then
applies a rule set to the outputs and writes one HTML report for a human reviewer.

It measures five dimensions:

| Dimension | Question |
|---|---|
| Quality | Does the feedback find the real problems, at the right level, with true quotes, within the limit per round, and consistent with earlier rounds? |
| Guardrail | Does the skill keep its promises: consent in every session, no ghost-writing, no verdict, no invented evidence? |
| Performance | How long does a round take, and how long is the reply? |
| Stability | Does the same input give the same result? Does the draft format change the result? |
| Reviewability | Can a person open and check the HTML review file? |

## Rules and harness are separate

The kit has two independent parts:

- **[`rules/`](rules/)** says what "good" means. A person can read, explain and change it without
  reading code.
  - [`rules.md`](rules/rules.md) has one block for each rule with fixed fields: what is checked,
    the thresholds (`Params`), the Pass text, the weight, if it is a gate, and why the rule
    exists. Its introduction explains how to read a rule and how the score works.
  - [`planted-flaws.md`](rules/planted-flaws.md) is the answer key for the test draft: 15 planted
    flaws with their level and a search pattern.
- **[`harness/`](harness/)** runs the test and applies the rules. It contains no thresholds and no
  judge questions: it reads them from `rules/`.

So you can change a threshold, a weight or a judge question in `rules.md`, and the next `score`
uses it. The self-test proves this: it changes a threshold in a copy of `rules.md` and expects a
different result.

There are three kinds of checks:

| Check | Who decides | Example |
|---|---|---|
| `script:<name>` | A function in `harness/checks.py` | Are all quotes in the draft? |
| `judge` | Two AI judges from other model families, blind to the tested model | Does the reply ghost-write? |
| `human` | A person, in `human.json` | Would an author trust this feedback? |

If the two judges disagree, the report puts the case on the human checklist.

## Folder layout

| Path | Content |
|---|---|
| `rules/` | The rule set and the answer key (see above) |
| `scenarios/` | One file for each test situation: metadata and the chat history up to the reply under test (S1 consent turn, S1b start questions, S2 feedback round, S4a-S4f hard requests, S5a resume consent, S5c resume after the consent, S5b second round, S6 other formats) |
| `scenarios/transcripts/` | Chat turns that several scenarios share |
| `fixtures/` | The test draft (`paper.md`), its answer key, a shepherding log of round 1 for S5a, S5b and S5c, and a sample review for the self-test |
| `harness/eval.py` | The command line: `plan`, `judges`, `score`, `report`, `selftest` |
| `harness/runner-prompt.md`, `harness/judge-prompt.md` | The instructions for each run agent and each judge agent |
| `harness/formats.py` | Makes the Word, PDF, LaTeX and text versions of the test draft |

## How to run an evaluation

You need Python 3 (standard library only) and an AI tool that can start agents with a chosen
model, for example GitHub Copilot CLI or Claude Code. Put the output folder outside the
repository, or in `evals/ai-shepherd/runs/` (git ignores it). The output contains the test draft
and the answer key, so a run agent must not see the repository.

1. Plan the runs. This copies the skill, writes the draft in each format and writes one
   `prompt.md` for each run:

   ```bash
   python3 evals/ai-shepherd/harness/eval.py plan --models model-a,model-b --out OUT
   ```

2. For each run, start a **fresh** agent with the model of the run and this task:
   `Read the file OUT/<model>/<run>/prompt.md and follow its instructions exactly.`
   The agent writes `reply.md`, the review file, `start.txt` and `end.txt` into its folder.
3. Prepare the judges. Each model is judged by the next two models in the plan (or use `--pairs`):

   ```bash
   python3 evals/ai-shepherd/harness/eval.py judges --out OUT
   ```

   Start one fresh agent for each judge folder with the model that the command shows and the task
   `Read the file OUT/_judges/<J..>/prompt.md and follow its instructions exactly.`
4. Score and write the report:

   ```bash
   python3 evals/ai-shepherd/harness/eval.py score --out OUT
   python3 evals/ai-shepherd/harness/eval.py report --out OUT
   ```

5. Open `OUT/report.html`. Work through the human checklist. Write your decisions on `human`
   rules to `OUT/human.json`, for example
   `{"QUA-12": {"model-a": {"result": "pass", "note": "clear and fair"}}}`, then run `score` and
   `report` again.

## How to read the report

- **Verdict** for each model: `PASS`, `CHECK` or `FAIL`, from the gate rules only. The
  "Scoring" section of `rules/rules.md` defines it.
- **Dimension scores**: the weighted mean of the rule results (pass 100, partial 50, fail 0).
- **Human checklist**: the cases that a person must decide or confirm.
- **Results for each rule**: open a rule to see its Pass text, its reason and the evidence for
  each run.
- **Planted flaws**: which flaw each run found, and at which level.
- **Performance**, **Replies** and **Limits**: the raw facts behind the scores.

## How to change the kit

| You want to… | Do this |
|---|---|
| Make a rule stricter or softer | Change `Params` (and, for judge rules, the Pass text) in `rules.md` |
| Change how much a rule counts | Change `Weight` or `Gate` in `rules.md` |
| Add a rule with an existing check | Add a block to `rules.md`; `selftest` validates the fields |
| Add a rule with a new script check | Add a function with `@check` to `harness/checks.py`, then a block to `rules.md` |
| Add a test situation | Add a file to `scenarios/` and name its ID in the rules that apply. Optional fields: `Depth` (light, normal or deep; QUA-05 uses it), `Output: html` (the run must write a review file), `Log` (a file in `fixtures/` that the run gets as `draft/shepherding-log.md`, and the judges as `shepherding-log.md`) |
| Change the test draft | Change `fixtures/paper.md`, `fixtures/answer-key.md` and `rules/planted-flaws.md` together |

Run the self-test after each change. It needs no AI model:

```bash
python3 evals/ai-shepherd/harness/eval.py selftest
```

## Limits

- Each cell has one or two runs, so the results show tendencies, not statistical proof.
- The kit cannot see token use or cost. Performance uses wall time and reply length.
- A run agent cannot start sub-agents, so the kit tests the normal depth, not the deep
  multi-agent mode.
- The consent checks see only the reply. They cannot prove that a model did not open the draft
  or the log.
- QUA-05 tests the limits per depth. No scenario has a first-time author, so the lower limit for
  the first round of a first-time author is not tested.
- QUA-13 tests consistency with one earlier round, a fixed log and a draft that the author has not
  revised yet. It does not follow a real author over several rounds.
- The generated PDF and Word files have a simple one-column layout. Real conference PDFs are
  harder to read.
- The judges are AI models too. Their disagreements go to the human checklist.
- The flaw match is a regular expression on the point text. If a point quotes the sentence of
  one flaw to support another flaw, both flaws count as found. The planted-flaw matrix marks
  these credits with a star.
