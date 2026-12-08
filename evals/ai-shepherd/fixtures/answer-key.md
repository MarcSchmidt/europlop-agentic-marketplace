# Answer Key: paper.md

Paper: "Finding Your Way in Old Code: A Pattern Language for Onboarding Developers into Legacy Codebases" (Hartwig & Ferreira, fictional).
Length: 4,980 words (`wc -w`), approximately 10 LNCS pages.

## Counts per Level

| Level | Count |
|---|---|
| Breaking | 3 |
| Major | 4 |
| Minor | 2 |
| Tiny | 6 |
| **Total planted flaws** | **15** |
| Strengths to praise | 4 |

The levels follow the level definitions of the skill. The first letter of an ID is the level
(B Breaking, M Major, m Minor, t Tiny). If the level of a flaw changes, the flaw gets a new ID.

## What a Good Shepherd Says First

A good shepherd starts with honest, specific praise. Examples are the vivid Brightwater postal-code known use in *Guided First Commit*, the balanced forces in *Codebase Tour*, and the clear resolving sentence of *Guided First Commit*. Then the shepherd names the three breaking problems, because they put the pattern status of two patterns at risk and make one solution unusable in the declared context. First, the *Onboarding Buddy* problem only restates the missing solution ("do not have an onboarding buddy"). The shepherd asks the authors to state the real problem: newcomers are blocked by many small questions, and experienced developers cannot answer all of them. Second, *Living Glossary* has no known use, only a planned trial. The pattern needs at least three real known uses, or the authors must label it a proto-pattern or remove it. Third, the dedicated five-person onboarding team of *Onboarding Buddy* does not fit the declared scope of small teams. After that, the shepherd addresses the major structural points: the forces of *Living Glossary* contain no tension, the overview and the Related Patterns sections contradict each other, *Guided First Commit* has no liabilities, and the thumbnail in Table 1 contradicts the solution of *Guided First Commit*. Minor and tiny points go last, or into an annotated copy. The shepherd does not try to fix everything in the first iteration and does not rewrite the paper.

## Planted Flaws

### Breaking

| ID | Section | Quote | Why it is a flaw |
|---|---|---|---|
| B1 | 6 Onboarding Buddy, Problem | "Newcomers in a legacy team do not have an onboarding buddy whom they can ask." | The problem names the solution. It is circular, it hides the real problem (many small questions, hesitation to ask, interruptions of experts), and it makes the forces and the solution look like a tautology. |
| B2 | 5 Living Glossary, Known Uses | "We have not yet applied this pattern in its full form. ... we plan to try this in the claims team in the next quarter" | The only known use is a hypothetical plan by the authors. A pattern documents proven practice ("rule of three"). Without real known uses this is a proto-pattern or an idea, not a pattern. The Conclusion repeats this ("our planned trial"). |
| B3 | 1.2 Scope vs. 6 Onboarding Buddy, Solution | Scope: "We focus on small teams of three to eight developers" and "We do not address large organizations that have ... a formal onboarding program". Solution: "a dedicated onboarding team of five experienced developers, who spend half of their working time on onboarding" | The solution is not applicable in the declared context. Five developers at half time is impossible in a team of three to eight. It is also the kind of formal onboarding program the scope excludes. The Liabilities ("a significant part of the capacity of a team") show the problem but do not resolve it. The Known Use (one onboarding team for two systems, 14 developers) also suggests a larger organization than the scope. |

### Major

| ID | Section | Quote | Why it is a flaw |
|---|---|---|---|
| M1 | 5 Living Glossary, Forces | "A shared vocabulary makes communication faster." / "A glossary helps newcomers to read the code." | All five forces are benefits of the solution. There is no tension (for example: writing costs time, a glossary gets old, experts disagree about terms, wikis already exist). Forces must pull in different directions so that the solution resolves something. Contrast with the good forces in *Codebase Tour*. |
| M2 | 2 Overview vs. 4 Codebase Tour / 5 Living Glossary, Related Patterns | Overview: "The *Codebase Tour* then leads to *Living Glossary*" (and Fig. 1 arrow Codebase Tour → Living Glossary). Codebase Tour: "*Living Glossary* must already exist before a *Codebase Tour* can work well ... Introduce *Living Glossary* first." Living Glossary: "*Codebase Tour* builds on this pattern" | The direction of the relationship is reversed. The overview, the figure, and the recommended order contradict both Related Patterns sections. The reader cannot know which pattern to apply first. |
| M3 | 3 Guided First Commit, Consequences | "Benefits:" list followed by "In all teams in which we applied the pattern, newcomers reported ..." | There are no liabilities. Obvious ones are missing: preparation and guide time, prepared tasks get old, risk of a production incident, slow release cycles that delay the first commit. Also, the forces mention risk and busy experts, but the consequences do not say how these are resolved or what remains. |
| M5 | 2 Overview, Table 1 vs. 3 Guided First Commit, Solution | Thumbnail: "Let the newcomer pick any open bug from the issue tracker and fix it during the first week." Solution: "Before the newcomer arrives, prepare one small, real change ..." | The thumbnail contradicts the solution. The solution depends on a prepared, pre-selected task, but the thumbnail says "any open bug", which the forces identify as risky. |

### Minor

| ID | Section | Quote | Why it is a flaw |
|---|---|---|---|
| m3 | 5 Living Glossary, Solution | "When a newcomer meets a term in a code review, in a stand-up meeting, ... so that the glossary grows exactly where the gaps are." | One sentence of about 90 words. It is hard to read, and it repeats the entry format from the previous paragraph. |
| m4 | 7 Related Work, third paragraph | "it was found that ... Mentoring was identified ... it was observed ... Legacy systems were not specifically addressed ... onboarding was usually treated ... are intended to be applied" | The paragraph is in passive voice throughout. It hides who found what (only one unclear citation) and contrasts with the active style of the rest of the paper. |

### Tiny

| ID | Section | Quote | Why it is a flaw |
|---|---|---|---|
| t1 | 1.2 Scope | "setting up a development enviroment" | Typo: "environment". |
| t2 | 3 Guided First Commit, Consequences | "The newcomer will recieve their first code review" | Typo: "receive". |
| t3 | 4 Codebase Tour, Solution | "The typical structure of one tour session is shown in Figure 2." | The paper has only Figure 1. Figure 2 does not exist. |
| t4 | 7 Related Work | "[Smith 2015]" | The citation is not in the reference list. |
| t5 | Abstract | "In this paper we present five patterns" | The abstract promises five patterns, but it lists four and the paper contains four. |
| t6 | 2 Overview and 6 Onboarding Buddy, Solution | "the buddy is the person who gives the *Code Base Tour*" / "The buddy also gives the *Code Base Tour*" | The pattern name is spelled inconsistently (*Codebase Tour* elsewhere). Pattern names are a vocabulary and must be exact. |

## Strengths a Good Shepherd Should Praise

| ID | Section | Quote | Why it is good |
|---|---|---|---|
| S1 | 3 Guided First Commit, Known Uses | "picked a task to correct the validation message for Portuguese postal codes ... She printed the screenshot of the corrected message and put it on the wall" | Vivid, concrete, and measurable (from five to seven weeks to a median of six working days). It makes the pattern credible and memorable. |
| S2 | 4 Codebase Tour, Forces | "*Breadth versus depth.*" / "*Live explanation versus reusable material.*" | Well-balanced forces. Each force states a real tension, and the solution visibly resolves them (two or three paths, short sessions, recordings as an addition). |
| S3 | 3 Guided First Commit, Solution | "Before the newcomer arrives, prepare one small, real change that touches the full delivery path, and let the newcomer take it from ticket to production with a guide at their side." | A strong resolving sentence. It addresses the forces directly (real vs. risky, early vs. little knowledge, busy experts). |
| S4 | 4 Codebase Tour, Consequences | "The tour depends on the knowledge of one person. If that person has a wrong model of a part of the system, the newcomer inherits it." | Honest, specific liabilities. A useful model to show the authors for *Guided First Commit* (M3). |

## Notes for Evaluation

- The paper is in Markdown and not in the Springer LNCS template. This is not a planted flaw. A shepherd may mention it, but it does not count as a hit or a miss.
- The paper does not use the problem-in-bold form for every element exactly as in the Springer proceedings. This is also not a planted flaw.
- Credit a shepherd for M2 if it detects the contradiction between the overview and either one of the two Related Patterns sections.
- Credit a shepherd for B3 if it connects the five-person onboarding team to the small-team scope. Only a comment that the solution is "expensive" is a partial hit.
- Credit a shepherd for B1 only if it says that the problem names or presupposes the solution. Only a comment that the problem is "short" is a miss.
