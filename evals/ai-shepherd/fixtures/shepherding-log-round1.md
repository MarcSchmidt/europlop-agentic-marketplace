# Shepherding log – Finding Your Way in Old Code: A Pattern Language for Onboarding Developers into Legacy Codebases

Consent: 2026-12-08 – "Yes. I am Lena Hartwig, the first author. My co-author Tomás and I agreed by mail that we can use AI tools for feedback." – all authors agree to AI processing (asked again in every session)
Author(s): Lena Hartwig, Tomás Ferreira  ·  Human shepherd: assigned  ·  AI use disclosed in paper: planned
Depth: normal  ·  Focus: none  ·  Format: Springer template, not yet  ·  Output: chat + HTML file

## Round 1 – Big picture – 2026-12-08

Consent in this session: 2026-12-08 – "Yes. I am Lena Hartwig, the first author. My co-author Tomás and I agreed by mail that we can use AI tools for feedback."

### Human shepherd's comments
- (a) "Please make clear early who your reader is."
- (b) "Onboarding Buddy feels like it contains more than one pattern."

### Positive points
- The known use of Guided First Commit is a real war story that a reader remembers.
- The forces of Codebase Tour have real tension, and its liabilities are honest.
- Table 1, Figure 1 and section 1.3 show the whole language and the form on one page.

### First impression of a reader
A small pattern language for onboarding developers into a legacy codebase. The reader got lost where the order of the patterns and the size of the onboarding team change between sections.

### Points
1. [Breaking] How does a five-person team at half time fit teams of three to eight developers? — passage: "a dedicated onboarding team of five experienced developers" — pattern: Matching Problem and Solution — direction: keep the named buddy as the core of Onboarding Buddy; the onboarding team leaves this pattern (a separate pattern, or dropped)
2. [Breaking] What shows that Living Glossary works, if the only known use is a plan? — passage: "We have not yet applied this pattern in its full form." — pattern: Convincing Solution — direction: keep Living Glossary as a full pattern and collect real known uses, also partial ones
3. [Major] The problem names the missing solution. What actually goes wrong? — passage: "do not have an onboarding buddy whom they can ask" — pattern: "Why"-Problems — direction: state what goes wrong for the newcomer, without naming the buddy
4. [Major] Which order do you mean: tour first or glossary first? — passage: section 2 and Figure 1 against the Related Patterns of Codebase Tour and Living Glossary — pattern: Big Picture — direction: one order everywhere; the authors choose it
5. [Major] Can you say Guided First Commit in one sentence that fits both Table 1 and the solution? — passage: "any open bug" — pattern: Patlets Drive Discussion — direction: the thumbnail follows the solution (a prepared task)
6. [Major] Forces are needs and limits that pull against each other. What makes the Living Glossary problem hard? — passage: section 5, Forces — pattern: Forces Define Problem — direction: rewrite the forces as tensions; keep the pattern
7. [Major] When does Guided First Commit fail? — passage: section 3, Consequences — pattern: Balanced Context — direction: add liabilities, if the authors know some
8. [Major] Where else did you see each pattern? Aim for three. — passage: Known Uses of all patterns — pattern: Convincing Solution — direction: more known uses from outside the authors' two settings
- Tiny: 7 small fixes noted for the "Form and finish" round (typos, a missing figure, a broken citation, the pattern count in the abstract, a pattern name spelled two ways)

### Author's responses
| # | Response | Status |
|---|---|---|
| 1 | "We agree. We keep the buddy and take the onboarding team out of this pattern." | open |
| 2 | "We look for known uses in our two companies and ask two colleagues." | open |
| 3 | "We will describe the newcomer's many small questions." | open |
| 4 | "Tour first, as in Figure 1. We will fix the Related Patterns sections." | open |
| 5 | "We change Table 1 to the prepared task." | open |
| 6 | "We will try 'want this – but that' for each force." | open |
| 7 | "In our two teams we saw no real downside. We do not want to invent liabilities, so we leave the consequences as they are." | not changed (deliberate) |
| 8 | "We ask in our network." | open |

### Open items for the next round
- Points 1 to 6 and 8: the authors revise the draft.
- Held back: 2 Major, 9 Minor, 7 Tiny – the reader of the paper, a third known use per pattern, the related work, the long sentence in Living Glossary, the move to the Springer template, and others.
