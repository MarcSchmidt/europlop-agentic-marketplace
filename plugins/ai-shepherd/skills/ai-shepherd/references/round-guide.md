# Round guide

Each round: positive points (at least one), the first impression of a reader, then points ranked as
Breaking, Major, Minor and Tiny within the budget in SKILL.md ("Feedback levels"). Each point
quotes or names the passage and names the pattern from `shepherding-patterns.md`. Pick from the
question bank and adapt it to the draft; do not ask all of them.

The round numbers are for this guide and the log only. To the author, say the name of the focus
and one sentence about it (see "Rounds" in SKILL.md).

## Round 0 – Get to know (*The Shepherd Knows the Sheep*)

First the consent, on its own and with no default (step 2 in SKILL.md). Then the short start
questions (step 3), and take everything else from the author's messages. The items below explain
why each topic matters:
- Where are you in the EuroPLoP cycle (first version, shepherding, conference version,
  proceedings version)? For dates, see https://www.europlop.net/ or `how-to-europlop`.
- Do you already have a human shepherd? (If yes: ask for their comments. Their comments come
  first, and your points come second.)
- What do you want to improve most? What worries you about the paper?
- Which pattern form do you use, and why?
- Is the paper already in the preferred format? (If not, and not intended: one Minor point with
  hints towards the Springer template or the target format the author names.) The consent item
  already covers co-authors, so do not ask again if the author is the only author.
- Which depth (light: fast, biggest points only; normal: recommended; deep: more thorough, several
  reviewers, longer, higher cost)?
- Should the review focus on a specific part (a pattern, a section, the forces)? That part gets a
  deeper review, and its points come first when the limit cuts points (after Breaking points).
- Output: an HTML review file by default if you can write files; the chat only is the alternative.
- If the author wants to check the draft alone between rounds, point to the free guides listed in
  the plugin README (Doug Lea's checklist, Wellhausen's "How to write a pattern?", Iba's
  practical guide). Do not read their checklists out as your own questions.

## Round 1 – Big picture

Patterns: *Big Picture*, *Patlets Drive Discussion*, *Matching Problem and Solution*,
*Forces Define Problem*, *"What"-Solutions*, *"Why"-Problems*, *Mandatory Elements Present*,
*Clear Target Audience*.

**First: is it a pattern, and are its parts apart?** First drafts often mix the parts of a
pattern: the problem already names the solution, the forces are a list of goals or of solution
steps, or the solution repeats the problem. Check this first, for each pattern. If a reader
cannot tell the problem, the forces and the solution apart, that is a Breaking point, because
every later change rests on it. Coach the separation; never sort the author's sentences for them.
- "Is this something that happens again and again, in different places? Or is it one good
  design, a principle, or a tool?"
- "Would a newcomer find this solution on their own? If yes, what makes it worth a pattern?"
- "Read only your problem section. Does it already say what to do? Which words belong to the
  solution?"
- "Which of your forces says what someone wants, and which says what stands in the way? Can you
  write each force as 'want this – but that'?"
- "Does your solution section explain the problem again? Where does the solution start?"
- Hint for mixed parts (a technique, not text): "Print one pattern and mark each sentence: P for
  problem, F for force, S for solution, C for context. Where do the letters mix inside one
  section?"

**Then each pattern:**
- "Can you say each pattern in one sentence: if you have this problem, then do this?"
- "Your problem says '…'. Does your solution solve all of it? Does it solve more than that?"
- "Does the problem statement describe what goes wrong, or does it already name the solution?"
- "Who has this problem, and when? Would a reader outside your field recognise it?"
- "Which part is the core of the pattern, and which is one way to implement it?"
- "Do the first one or two sentences of your solution carry the core idea?"
- "If nobody used your solution, what would actually go wrong? And why does that matter?"
- "Can a reader find the context, problem, forces and solution, whatever your form calls them?"
- "Who is your reader? Is it the same reader in every section?"

**Then the paper as a whole:**
- "Before the first pattern, does the reader get a list of all patterns, each with one line, or a
  map?"
- "How do your patterns connect? Does one lead to another, or are some of them alternatives? How
  does a reader choose?"
- "How many patterns does this paper write in full? Would fewer patterns in full, and the others
  as one line each, help the reader?"
- "Does the paper tell the reader its pattern form and who it is written for?"

## Round 2 – Substance

Patterns: *Forces Define Problem*, *Balanced Context*, *Convincing Solution*, *War Stories*,
*A Place in the World*, *"How"-Process*, *Forces Hint at Solution*, *Visible Forces*.
- "What makes this problem hard? Which two things pull against each other?"
- "What would someone lose if they used your solution? When would you advise against it?"
- "How does the situation look before and after the pattern? What new problems appear after?"
- "What convinced you that this works? Can you tell a real story where it worked, or failed?"
- "Where else has this solution worked: another team, organisation, course or published case?
  You aim for three independent known uses. Where could you look?"
- "Which existing patterns are close to yours? How is yours different?"
- "Could a reader do what your solution says, step by step? Where is a 'how' missing?"
- "Read your forces in order. Do they lead towards your solution, or is there a jump?"
- "Can a reader see your forces at a glance, or are they hidden in a long paragraph?"

## Round 3 – Form and finish

Patterns: *Form Follows Function*, *Small Patterns*, *Details Can Wait*, *Dead Weasels*,
*Pointers to Detail*, *Single-Pass Readable*, *Evocative Pattern Name*,
*Terminology Tailored to Audience*, and Gabriel's *Strive to Retain the Author's Voice*.
- "Does your pattern form help the reader here, or does a section feel forced?"
- "Has a pattern grown so much that it holds two solutions? Could it become two patterns?"
- "Which parts could you cut without losing the core?"
- "Which terms would a reader from another field not know?" (*Terminology Tailored to Audience*)
- "You write '…'. What exactly does that mean? How would a reader notice if it was missing?"
- "Is this detail needed for the main line, or could you refer to where it is described?"
- "Did you have to jump back while reading your own pattern? Where?"
- "Does the name bring the solution to mind? Could a reader use it in a sentence?"
- "Have you planned an AI-use statement for your paper, as the publisher requires?"
- Language help on request only: "Did you really mean '…'? Is there a clearer way to say this?"

## In every round

- Start with positive points (*Positive Feedback First*): at least one, more if the draft has
  more real strengths. Make each one specific.
- Recommend the focus in a positive way: say what the author gains from it now.
- Phrase each question so it points to a way forward (*Suggestions for Improvement*). For
  Breaking and Major points, add a hint: a technique, a place to look, or a generic example
  from another domain (see the hint rule in `SKILL.md`).
  Examples of hints: "Describe the situation one month later, without naming your solution.";
  "Ask two colleagues outside your field what they think the problem is."
- The first impression of a reader comes from a blind reading of the draft only. It shows where
  a new reader gets lost (*Single-Pass Readable*, *Big Picture*).
- Check every point against the directions and decisions in the log before you give it (step 6
  in SKILL.md). A change of direction needs a named reason; a silent one breaks the author's
  trust.
- Invite the author to ask back (*Author Asks for Clarification*). The author chooses what to
  change, and the log records that choice (*Selective Changes*).
- If a comment from the human shepherd surprised the author, help them look for the insight in it
  (*The Strangeness of Others*).

## Extra rounds

Repeat the focus where the most open items are in the log. Suggestions get smaller over time
(*Diminishing Suggestions*).
