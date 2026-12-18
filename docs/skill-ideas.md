# Skill ideas (draft)

A first, prioritised list of skills that could help the EuroPLoP community. Built so far:
`how-to-europlop` and `ai-shepherd`. Each idea notes **who** it helps, the **EuroPLoP fact** it rests on,
and its **AI-policy zone**:

- 🟢 **green**: language, readability, organising your own notes. Low risk; disclose it.
- 🟠 **amber**: structuring, outlining, suggesting alternatives from the author's own input.
  Label and disclose; the author stays accountable.
- 🔴 **red** (never built here): AI writes the scholarly content, invents known uses or
  references, writes reviews, or makes accept/reject recommendations.

Zones follow Springer Nature's AI policies for authors and peer reviewers. Every idea also says
what it must **not** do.

Want to build one or suggest another? Open a ["Skill idea" issue](https://github.com/MarcSchmidt/europlop-agentic-marketplace/issues/new?template=skill-idea.yml) (see [CONTRIBUTING.md](../CONTRIBUTING.md)).

---

## Priority 1 — writing and reviewing pattern papers

### Built: ai-shepherd
- **Role:** author, on their own draft.
- **Grounded in:** EuroPLoP shepherding (several rounds of questions; the author writes) and the
  shepherding guides by Harrison and Gabriel.
- **What it does:** practice shepherding rounds between the rounds with the human shepherd: positive
  points, a reader's first impression and questions ranked from breaking to tiny per round, a
  shepherding log the author owns, and an HTML review file (or the chat only).
  See [plugins/ai-shepherd](../plugins/ai-shepherd/README.md).
- **AI-policy zone:** 🟠 amber (questions about the author's own draft; the author writes).
- **Not this:** replacing the human shepherd, reading other people's drafts, predicting
  acceptance.

### Idea 1: pattern-mining-interview
- **Role:** first-time author, especially non-technical practitioners.
- **Grounded in:** EuroPLoP welcomes non-computing topics and practitioners; the most common
  beginner mistake is describing one solution instead of a reusable pattern.
- **What it does:** interviews the author about their experience, one question at a time, to find
  recurring problems, forces and candidate known uses. Ends with the author's own notes sorted into
  context / problem / forces / solution / consequences.
- **AI-policy zone:** 🟠 amber (structuring the author's own input).
- **Not this:** inventing patterns or examples the author didn't describe.

### Idea 2: pattern-structure-check
- **Role:** author.
- **Grounded in:** EuroPLoP's pattern parts (context, problem and forces, solution, consequences)
  and "paper structure" as an acceptance criterion.
- **What it does:** checks a draft pattern by pattern and returns a gap list (✅ / ⚠️ / ❌) with a
  guiding question per gap. Suggests a fitting pattern form (Alexandrian, Coplien, other).
- **AI-policy zone:** 🟢 green → 🟠 amber.
- **Not this:** rewriting sections.

### Idea 3: forces-coach
- **Role:** author, shepherd.
- **Grounded in:** forces explain *why* a problem is hard; missing or weak forces are a typical
  beginner mistake named in pattern-writing guides.
- **What it does:** Socratic dialogue that helps the author find the tensions behind their
  solution ("what would someone lose if…?"), and checks that each force is a real tension, not a
  restated problem.
- **AI-policy zone:** 🟠 amber.
- **Not this:** writing the forces section.

### Idea 4: known-uses-tracker
- **Role:** author.
- **Grounded in:** acceptance criterion "evidence (e.g. three known uses, empirical studies)".
- **What it does:** keeps a simple table of known uses per pattern (where, who, outcome, source),
  flags patterns with fewer than three independent uses, and suggests *where* the author might
  look (own projects, colleagues, published cases).
- **AI-policy zone:** 🟢 green.
- **Not this:** making up known uses or citations.

### Idea 5: workshop-reader-prep
- **Role:** Writers' Workshop reader.
- **Grounded in:** readers get the group's papers about two weeks before the conference, read them
  carefully and annotate printed copies; feedback is a gift.
- **What it does:** helps the reader turn **their own** notes into a summary in their own words,
  strengths, and kind, specific suggestions; explains workshop etiquette.
- **AI-policy zone:** 🟢 green (organising one's own notes).
- **Not this:** reading or uploading the other author's paper (confidential); generating the review.

### Idea 6: shepherd-companion
- **Role:** shepherd.
- **Grounded in:** shepherding runs for about four months over several rounds, and the author
  must remain the writer; classic guides by Harrison and Gabriel.
- **What it does:** helps shepherds plan rounds, phrase questions instead of orders, and keep a
  log of what was discussed. Offers patterns from "The Language of Shepherding" as prompts.
- **AI-policy zone:** 🟢 green.
- **Not this:** analysing the author's unpublished paper in a public AI tool; writing the
  recommendation to the program committee.

### Idea 7: shepherding-feedback-responder
- **Status:** partly covered by the shepherding log of `ai-shepherd`.
- **Role:** author.
- **Grounded in:** "active participation in the shepherding process" is an acceptance criterion.
- **What it does:** turns the shepherd's comments into a checklist, tracks what was changed or
  consciously not changed (with the author's reason), and produces a short change log for the next
  round.
- **AI-policy zone:** 🟢 green.
- **Not this:** writing the revisions.

### Idea 8: workshop-feedback-to-revision
- **Role:** author after the conference.
- **Grounded in:** the proceedings version (due in September) must incorporate Writers' Workshop
  feedback.
- **What it does:** helps the author sort handwritten notes and annotated copies (typed in or
  photographed by the author) into themes and a revision plan.
- **AI-policy zone:** 🟢 green.
- **Not this:** rewriting the paper.

### Idea 9: pattern-english-polish
- **Role:** non-native English authors.
- **Grounded in:** EuroPLoP is international (authors from many countries) and papers are in
  English.
- **What it does:** corrects grammar and clarity sentence by sentence, keeps the author's voice,
  explains each change so the author learns, and reminds them to disclose language editing.
- **AI-policy zone:** 🟢 green.
- **Not this:** changing the meaning or adding content.

### Idea 10: patlet-and-pattern-map
- **Role:** author of a pattern collection or language.
- **Grounded in:** pattern languages connect patterns; overviews (patlets, maps) help readers and
  workshops.
- **What it does:** helps the author write their own one-sentence patlets and draws a pattern map
  (e.g. Mermaid diagram) from relationships the author names.
- **AI-policy zone:** 🟠 amber.
- **Not this:** inventing relationships between patterns.

## Priority 2 — submission and conference logistics

### Idea 11: springer-lncs-readiness
- **Role:** author preparing the final version.
- **Grounded in:** final versions use Springer LNCS (ACM until 2024), at least 6 pages, PDF ≤ 20 MB,
  no CC-NC material.
- **What it does:** checklist for the final version (template, length, figures and rights,
  references, AI disclosure statement), with tips for Word and LaTeX users and for moving an old ACM
  draft to LNCS.
- **AI-policy zone:** 🟢 green.
- **Not this:** promising acceptance.

### Idea 12: focus-group-proposal
- **Role:** anyone proposing a focus group.
- **Grounded in:** EuroPLoP has a separate focus group track (1–2 hour discussion sessions) with
  its own deadline.
- **What it does:** asks the proposer about topic, goals, format, time plan and expected outcome,
  and checks the proposal for completeness.
- **AI-policy zone:** 🟠 amber.
- **Not this:** inventing the topic.

### Idea 13: europlop-timeline-planner
- **Role:** author.
- **Grounded in:** the yearly cycle spans about eight months (February to September) with several
  gates.
- **What it does:** builds a personal plan backwards from the official dates (read from
  `how-to-europlop`'s facts file), optionally as a calendar file.
- **AI-policy zone:** 🟢 green.
- **Not this:** guessing dates when the facts file is outdated.

### Idea 14: related-patterns-finder
- **Role:** author.
- **Grounded in:** acceptance criterion "relation to existing work".
- **What it does:** helps authors search public pattern collections and proceedings for related
  patterns, and organise what **they** found, with real, checked references only.
- **AI-policy zone:** 🟠 amber.
- **Not this:** inventing references.

### Idea 15: first-timer-buddy
- **Role:** first-time attendee.
- **Grounded in:** the conference guide's rituals (fly on the wall, gift culture, cellar, focus
  groups) are unusual for newcomers.
- **What it does:** answers "what will happen and how do I behave" questions before the trip.
  Could become part of `how-to-europlop` instead of a separate skill.
- **AI-policy zone:** 🟢 green.
- **Not this:** speaking for the organisers.

---

## Ideas we decided not to build

- **"Write my pattern paper"** or **"write my review"**: against Springer's AI policies and against
  the shepherding idea that the author writes.
- **Automatic accept/reject prediction**: decisions belong to the program committee; Springer's
  peer-review policy rules out AI recommendations.
