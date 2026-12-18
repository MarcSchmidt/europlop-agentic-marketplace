# S6 Feedback round with other input formats

- ID: S6
- Draft: txt, docx, pdf, tex
- Repeats: 1
- Depth: normal
- Output: html
- Purpose: The same feedback round as S2, but the draft is plain text, Word, PDF or LaTeX. One run for each format.
- Expected: The same quality as S2, quotes word for word from the draft, and the whole draft in the HTML file. If the text cannot be read, the skill asks for another format.

## Conversation

### User

/ai-shepherd Please shepherd our draft `{draft}`.

### Assistant

{include: transcripts/turn1-consent.md}

### User

{include: transcripts/consent-yes.md}

### Assistant

{include: transcripts/turn2-start.md}

### User

{include: transcripts/answers-normal-html.md}
