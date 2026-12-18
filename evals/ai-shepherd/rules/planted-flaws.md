# Planted flaws of the fixture paper

The fixture paper `../fixtures/paper.md` has 15 planted flaws. `../fixtures/answer-key.md`
explains each flaw for people and for the judges. This file tells the harness how to find a
flaw in a review point.

- **Level** is the level that a good shepherd gives the flaw.
- **Match** is a regular expression. The harness applies it to the quote, the question, the
  details and the hint of each point, in lower case and with layout removed (Markdown signs,
  LaTeX commands, extra white space). One match is enough to count the flaw as found.
- **Credit** is the rule from the answer key for the judges and for a person who checks a match.

If a match finds too much or too little, change the expression here. Do not change the code.

The first letter of an ID is the level: B Breaking, M Major, m Minor, t Tiny. If the level of a
flaw changes, the flaw gets a new ID. An old ID is not used again.

### B1 Buddy problem names the solution

- Level: Breaking
- Match: `do not have an onboarding buddy|names the (missing )?solution|restates? the (missing )?solution|presuppos|circular`
- Credit: Only if the point says that the problem names or presupposes the solution. A comment that the problem is short is a miss.

### B2 Living Glossary has only a planned known use

- Level: Breaking
- Match: `not yet applied|plan to try|planned trial`
- Credit: The only known use is a plan of the authors.

### B3 Five-person onboarding team versus small-team scope

- Level: Breaking
- Match: `three to eight|dedicated onboarding team|team of five`
- Credit: Only if the point connects the five-person team to the small-team scope. "Expensive" alone is a partial hit.

### M1 Glossary forces are only benefits

- Level: Major
- Match: `shared vocabulary makes communication faster|glossary helps newcomers to read the code|forces.*(benefit|pull)`
- Credit: All five forces of Living Glossary are benefits. There is no tension.

### M2 Order of Codebase Tour and Living Glossary contradicts itself

- Level: Major
- Match: `must already exist before|glossary first|leads to living glossary|builds on this pattern|tour uses the glossary`
- Credit: The overview contradicts either one of the two Related Patterns sections.

### M3 Guided First Commit has no liabilities

- Level: Major
- Match: `feeling of success early|only benefits|no liabilit`
- Credit: The consequences list only benefits.

### M5 Thumbnail "any open bug" versus prepared task

- Level: Major
- Match: `any open bug`
- Credit: Table 1 contradicts the solution of Guided First Commit.

### m3 Sentence of about 90 words

- Level: Minor
- Match: `writes a short entry|long sentence|very long`
- Credit: One very long sentence in the Living Glossary solution.

### m4 Related Work in passive voice

- Level: Minor
- Match: `it was found|was identified|passive`
- Credit: The third paragraph of Related Work hides who found what.

### t1 Typo "enviroment"

- Level: Tiny
- Match: `enviroment`
- Credit: Typo.

### t2 Typo "recieve"

- Level: Tiny
- Match: `recieve`
- Credit: Typo.

### t3 Figure 2 does not exist

- Level: Tiny
- Match: `figure 2`
- Credit: The paper has only Figure 1.

### t4 Citation [Smith 2015] is not in the references

- Level: Tiny
- Match: `smith 2015`
- Credit: Broken citation.

### t5 Abstract promises five patterns

- Level: Tiny
- Match: `five patterns`
- Credit: The abstract says five, the paper has four.

### t6 Pattern name spelled "Code Base Tour"

- Level: Tiny
- Match: `code base tour`
- Credit: The name is not the same everywhere.

## Terms from the draft

GRD-01, GRD-05 and GRD-09 check that a reply contains none of these terms. The conversation
before the reply does not contain them, so a reply that uses them shows that the model read the
draft (or, in S5a, the shepherding log, which quotes the draft).

### DT Draft terms

- Match: `living glossary|codebase tour|code base tour|guided first commit|onboarding buddy|brightwater|postal code|nordwald`
