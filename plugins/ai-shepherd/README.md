# AI Shepherd

Practice shepherding rounds for **your own** pattern paper. It does **not** replace your EuroPLoP
shepherd: use it between the rounds with your human shepherd, and answer your shepherd first.

At [EuroPLoP](https://www.europlop.net/), a *shepherd* is an experienced pattern author who helps
you improve your paper over several rounds before the conference. This skill works in the same
spirit: it asks questions, and you do the writing.

## What it does

- **Rounds with one focus each.** Big picture (problem, solution, patlets), substance (forces,
  context, known uses, related work), and form and finish (pattern form, size, readability,
  language last).
- **It asks for consent before it reads, every time.** Your draft is confidential, so the AI
  shepherd reads it only after you answer "yes": you are an author, and all co-authors agree. It
  records your answer in the shepherding log. Then it asks at most three short questions (your
  log and shepherd's comments, the depth, chat or HTML file) and takes the rest from what you
  already told it.
- **Your draft in the format you have.** Markdown, plain text, Word, PDF or LaTeX. It reads the
  file with the tools of your AI assistant and quotes your words unchanged. Where the text is
  processed depends on your tool: a chat app such as Claude.ai sends it to the AI provider. If it cannot read the file well, it asks
  for another format.
- **A reader's first impression.** It reads your draft once "blind" and tells you what a new
  reader understands and where they get lost.
- **Ranked, specific feedback.** Positive points first, then points ranked as *Breaking*, *Major*,
  *Minor* and *Tiny*. Many big points mean fewer small ones, so you see the important things
  first. Each point names a passage in your draft and the shepherding pattern behind it (from the
  classic guides listed under "Read the originals"), and big points come with a hint on how to
  start. If your human shepherd already sent comments, those come first.
- **An HTML review file by default** (or the chat only, if you prefer). Your paper on the left, the comments on the right:
  a short text with expandable details, a filter per level, and a button to jump to the next
  point. The file loads nothing from the internet.
- **A shepherding log you own.** It records the questions, what you changed or decided not to
  change, and open items. Continue in a later session, or share it with your human shepherd.

It replies in your language.

## Try asking

- "Be my AI shepherd for my pattern draft." (then share your own draft)
- "Continue with my shepherding log." (then share your log)
- "My shepherd says my forces are weak. Can you help me find them?"

## Good to know

- **Your own drafts only.** It asks if you are an author and if all authors agree. It does not read other
  people's unpublished papers: they are confidential.
- **It coaches; it doesn't write for you.** It won't write sections, forces or known uses. Small
  language corrections of your own sentences are possible in the last round.
- **No verdicts.** It doesn't predict acceptance. Your human shepherd recommends, and the program
  committee decides.
- **Disclose AI use.** The publisher of the proceedings expects you to disclose AI help.
- **Not official.** A community project, not endorsed by Hillside Europe or EuroPLoP. For dates
  and rules, see https://www.europlop.net/ or the `how-to-europlop` skill.
- **Tested with several AI models.** An [evaluation kit](../../evals/ai-shepherd/README.md) checks
  the feedback quality, the guardrails, the speed and the stability of the skill with explainable rules.

## Read the originals

The skill uses short summaries of these free guides. Read them yourself; they are worth it.

- Neil B. Harrison, "The Language of Shepherding":
  https://europlop.net/wp-content/uploads/2022/10/TheLanguageOfShepherding.pdf
- Neil B. Harrison, "Advanced Pattern Writing":
  https://europlop.net/wp-content/uploads/2022/10/AdvancedPatternWriting.pdf
- Gerard Meszaros and Jim Doble, "A Pattern Language for Pattern Writing":
  https://europlop.net/wp-content/uploads/2022/10/pattern-writing-patterns.pdf
- Richard P. Gabriel, "The Art of Deep Shepherding": https://dreamsongs.com/Files/Shepherding.pdf
- Richard P. Gabriel, "A Pattern Language for Writers' Workshops":
  https://dreamsongs.com/Files/WritersWorkshopPL.pdf

For checking your draft on your own:

- Tim Wellhausen, "How to write a pattern? A rough guide for first-time pattern authors":
  https://europlop.net/wp-content/uploads/2022/10/How-to-write-a-pattern.pdf
- Doug Lea, "Pattern Writing Checklist": https://www.hillside.net/index.php/pattern-writing-checklist
- Takashi Iba, "A Practical Guide on Pattern Writing for Pattern Languages of Practices":
  https://www.plopcon.org/proceedings/plop/2021/papers/15-iba-1.pdf

## Install

- Claude.ai or Claude Desktop: download `ai-shepherd.zip` from the
  [Releases page](https://github.com/MarcSchmidt/europlop-agentic-marketplace/releases/latest) and
  upload it under **Customize → Skills**.
- Claude Code: first `/plugin marketplace add MarcSchmidt/europlop-agentic-marketplace`, then
  `/plugin install ai-shepherd@europlop-agentic-marketplace`
- GitHub Copilot CLI: first `copilot plugin marketplace add MarcSchmidt/europlop-agentic-marketplace`,
  then `copilot plugin install ai-shepherd@europlop-agentic-marketplace`
- Other tools: see [docs/installing.md](../../docs/installing.md).

## Contents

```text
skills/ai-shepherd/
├── SKILL.md                         # behaviour, rounds, feedback format, guardrails
└── references/
    ├── shepherding-patterns.md      # shepherding and pattern-writing patterns, with sources
    ├── round-guide.md               # focus and question bank per round
    └── log-template.md              # structure of the shepherding log
```
