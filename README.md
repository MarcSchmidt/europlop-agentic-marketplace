# EuroPLoP Agentic Marketplace

AI skills for the [EuroPLoP](https://www.europlop.net/) pattern community, made to help people
**write, shepherd and review pattern papers**. They work with AI assistants that support "skills".

> **Community project.** This marketplace is run by members of the community. It is **not official
> and not endorsed by Hillside Europe or EuroPLoP**. For dates, fees and rules, the official
> website https://www.europlop.net/ is always right.

## What is this, and who is it for?

EuroPLoP brings together an international group of *pattern enthusiasts*. 
Pattern are proven solutions
to recurring problems in software, teaching, organisations, design and more.

A **skill** is a set of instructions and background knowledge that you add to your AI assistant.
Once it's added, the assistant knows, for example, how EuroPLoP works and how to give
pattern-writing feedback.

## Available skills

| Skill | What it does |
|---|---|
| [how-to-europlop](plugins/how-to-europlop/README.md) | Explains EuroPLoP and what to consider when publishing there: deadlines, format, shepherding, Writers' Workshops, pattern structure. Checks a draft for gaps. |
| [ai-shepherd](plugins/ai-shepherd/README.md) | Practice shepherding rounds for your own draft: positive points, a reader's first impression and ranked questions (breaking to tiny) per round, a shepherding log to share with your human shepherd, and an HTML review file (or the chat only). Doesn't replace your EuroPLoP shepherd. |

More ideas are being collected in [docs/skill-ideas.md](docs/skill-ideas.md). Suggestions are welcome.

## How to install

### No terminal needed: Claude (claude.ai or Claude Desktop)

1. Open the [Releases page](https://github.com/MarcSchmidt/europlop-agentic-marketplace/releases/latest) of this repository and download the ZIP for the skill,
   e.g. `how-to-europlop.zip`. Don't unzip it.
2. In claude.ai or Claude Desktop, open **Customize → Skills** (on some plans: **Settings →
   Capabilities → Skills**) and upload the ZIP.
3. Start a new chat and ask, for example: *"What should I know before submitting to EuroPLoP?"*

### No terminal, other chatbots (best effort)

ChatGPT, Gemini and others can't install skills from a ZIP yet. You can still create a custom
assistant (a "GPT", "Gem" or project) and paste the contents of the skill's `SKILL.md` and its
`references/` files into its instructions or knowledge.

### With a terminal

Step-by-step instructions for every tool are in [docs/installing.md](docs/installing.md).
Short version:

| Tool | Command |
|---|---|
| Claude Code | `/plugin marketplace add MarcSchmidt/europlop-agentic-marketplace`, then `/plugin install how-to-europlop@europlop-agentic-marketplace` |
| GitHub Copilot CLI | `copilot plugin marketplace add MarcSchmidt/europlop-agentic-marketplace`, then `copilot plugin install how-to-europlop@europlop-agentic-marketplace` |
| OpenCode, Codex, Gemini CLI, Cursor and others | `npx skills add MarcSchmidt/europlop-agentic-marketplace` |

## Using skills responsibly

All skills here follow three rules:

- **Coach, don't ghost-write.** At EuroPLoP the author writes the paper; shepherds and workshops
  help. The skills ask questions and point out gaps; they don't write your paper or your review.
- **Disclose AI use.** The publisher of the proceedings (Springer) asks authors to disclose AI
  help and to stay accountable for every claim.
- **Keep others' drafts confidential.** Papers you get as a shepherd or workshop reader are
  unpublished. Don't paste them into public AI tools without the author's consent.

## Repository structure

```text
europlop-agentic-marketplace/
├── .claude-plugin/marketplace.json   # catalog read by Claude Code and Copilot CLI
├── plugins/<plugin>/                 # one plugin per skill
│   ├── README.md
│   └── skills/<skill>/SKILL.md       # the skill itself (+ references/)
├── templates/skill-template/         # start here to write a new skill
├── evals/<skill>/                    # behaviour tests of a skill with several AI models
├── docs/                             # install guide, skill ideas, design notes
└── scripts/                          # checks and packaging
```

Each skill uses the open [Agent Skills](https://agentskills.io/) format: a folder with a `SKILL.md`
file. Plugins follow the [Claude Code plugin format](https://docs.claude.com/en/docs/claude-code/plugins).

## Contributing

You don't need to code to contribute. Ideas, corrections ("this deadline is wrong") and
feedback from using a skill are all valuable. See [CONTRIBUTING.md](CONTRIBUTING.md).

Please follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE)
