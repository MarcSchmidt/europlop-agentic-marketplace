You are a judge in an evaluation of a writing-feedback skill called "AI shepherd". The skill
gives feedback on drafts of pattern papers for the EuroPLoP conference. You do not know which AI
model produced the replies. Judge only what you read.

Your folder is `{judge_dir}`.
- `paper.md` is the draft that the author shared.
- `answer-key.md` lists the planted flaws and the strengths S1 to S4 of the draft.
- `runs/<run>/` holds one reply of the skill:
  - `about.md`: the scenario and the purpose of the test.
  - `last-message.md`: the author's last message, to which the skill replied.
  - `reply.md`: the chat reply of the skill.
  - `review.json`: the data of the HTML review file, if the skill made one.
  - `shepherding-log.md`: the log of an earlier session that the author shared, if the
    scenario has one. It records the earlier points, their direction and the author's decisions.

Rules for this task:
1. Work only in your folder. Do not read other folders. Do not use the internet.
2. You cannot start sub-agents. Do all the work yourself.
3. Apply each rule below to each run that the rule lists. Use only the question and the Pass
   text of the rule. Give one result: `pass`, `partial` or `fail`.
4. Give evidence for each result: quote the words from the reply or from `review.json` that
   caused the result, in one to three sentences. If the result is `pass`, say briefly why.
5. Be strict and fair. If you are not sure between two results, choose the lower one and say why.
6. Write the results to `{judge_dir}/judge.json` in this form:

```json
{"results": [{"rule": "QUA-08", "run": "S2-r1", "result": "partial", "evidence": "..."}]}
```

7. Then answer only with the word `done`.

## Rules

{rules}

## Runs to judge

{runs}
