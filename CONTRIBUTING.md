# Contributing

Thank you for helping! You don't need to be a programmer. Most useful contributions are about
content: correct facts, clear explanations, good questions for authors.

## Ways to contribute

| You want to… | Do this |
|---|---|
| Report a wrong date, broken link or confusing answer | Open a [**Problem report**](https://github.com/MarcSchmidt/europlop-agentic-marketplace/issues/new?template=problem.yml) issue |
| Suggest a new skill | Open a [**Skill idea**](https://github.com/MarcSchmidt/europlop-agentic-marketplace/issues/new?template=skill-idea.yml) issue; it asks a few simple questions |
| Improve the text of a skill | Edit the file on GitHub (pencil icon) and propose the change |
| Build a new skill | Follow "Adding a skill" below |

All contributions are reviewed by maintainers before they're published.

## Rules every skill follows

These protect authors, reviewers and the community. Pull requests that break them won't be merged.

1. **Coach, don't ghost-write.** A skill may ask questions, explain, check and point out gaps. It
   must not write or rewrite a paper, pattern or review for the user. Small language corrections
   of the user's own sentences are fine.
2. **Keep drafts confidential.** Papers from shepherding and Writers' Workshops are unpublished.
   A skill must never ask users to paste someone else's draft into an AI tool, and must remind
   them not to do so without the author's consent.
3. **Disclose AI use.** Skills that help with writing remind authors to disclose AI help, as the
   publisher requires.
4. **No invented evidence.** No made-up known uses, references, people or dates.
5. **Not official.** Skills never speak for Hillside Europe or EuroPLoP and point to
   https://www.europlop.net/ for official information.
6. **Plain language.** Write for an international audience that is often non-technical.
7. **Year-specific facts in one place.** Dates and fees belong only in
   `plugins/how-to-europlop/skills/how-to-europlop/references/conference-facts.md`, with a
   "Last verified" date and source links. Other skills refer to that file.

See [docs/skill-ideas.md](docs/skill-ideas.md) for the green / amber / red AI-policy zones.

## Adding a skill

1. Copy `templates/skill-template/` to `plugins/<skill-name>/skills/<skill-name>/`.
   Use lowercase letters, digits and hyphens for `<skill-name>` (max 64 characters).
2. Edit `SKILL.md`:
   - `name:` must equal the folder name.
   - `description:` says what the skill does **and when to use it** (max 1024 characters). AI
     tools use this text to decide when to load the skill.
   - Keep `SKILL.md` short; put longer background into `references/` files.
3. Add `plugins/<skill-name>/README.md` for humans: what it does, example questions, limits.
4. Add an entry to `.claude-plugin/marketplace.json`:
   ```json
   {
     "name": "<skill-name>",
     "description": "<one sentence>",
     "version": "0.1.0",
     "source": "./plugins/<skill-name>"
   }
   ```
5. Add a row to the "Available skills" table in `README.md`.
6. Run the checks (Python 3, no extra packages):
   ```bash
   python3 scripts/validate.py
   python3 scripts/selftest.py
   ```
   Optional, if installed: `claude plugin validate .` and `npx skills add . --list`.
   If the skill has an evaluation kit in `evals/<skill-name>/`, `scripts/selftest.py` also runs
   its self-test. To test the behaviour of the skill with several AI models, follow the kit's
   README, for example [evals/ai-shepherd/README.md](evals/ai-shepherd/README.md).
7. Try the skill in at least one AI tool, then open a pull request.

## Updating the yearly facts

When the new call for papers is published on https://www.europlop.net/:

1. Update `conference-facts.md` (timeline, fees, people, rules) from the official pages.
2. Change **Last verified**, **Conference year described** and the "outdated after" note.
3. Mention the source pages in your pull request.

## Releases

Maintainers create a release by pushing a tag such as `v0.2.0`. A workflow then attaches one ZIP
per skill to the GitHub release, for people who upload skills in Claude.ai.
