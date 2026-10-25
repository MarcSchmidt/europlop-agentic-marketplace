# Installing the skills

Repository: <https://github.com/MarcSchmidt/europlop-agentic-marketplace>
Skill used in the examples: `how-to-europlop`.

## 1. Claude.ai or Claude Desktop (no terminal)

1. Go to the [**Releases** page](https://github.com/MarcSchmidt/europlop-agentic-marketplace/releases/latest) and download `how-to-europlop.zip`.
2. In Claude, open **Customize → Skills** (or **Settings → Capabilities → Skills**, depending on
   your plan and app version).
3. Click **Upload skill** and pick the ZIP file.
4. Make sure the skill is switched on, then start a new chat.

Updating: download the newer ZIP from [Releases](https://github.com/MarcSchmidt/europlop-agentic-marketplace/releases/latest) and upload it again.

## 2. ChatGPT, Gemini, other chat apps (no terminal, best effort)

These apps don't load skill folders directly. Create a custom assistant instead:

- **ChatGPT:** create a GPT or a Project → paste `SKILL.md` into the instructions → upload the
  files from `references/` as knowledge.
- **Gemini:** create a Gem → paste `SKILL.md` into the instructions → add the `references/` files.

The assistant then behaves similarly, but may not follow the instructions as reliably.

## 3. Claude Code

```text
/plugin marketplace add MarcSchmidt/europlop-agentic-marketplace
/plugin install how-to-europlop@europlop-agentic-marketplace
```

Run `/plugin` to browse, update or remove plugins.

## 4. GitHub Copilot CLI

```bash
copilot plugin marketplace add MarcSchmidt/europlop-agentic-marketplace
copilot plugin install how-to-europlop@europlop-agentic-marketplace
copilot plugin marketplace browse europlop-agentic-marketplace
```

## 5. Any agent via `npx skills` (OpenCode, Codex, Gemini CLI, Cursor, Claude Code, Copilot, …)

Needs [Node.js](https://nodejs.org/).

```bash
npx skills add MarcSchmidt/europlop-agentic-marketplace                         # all skills
npx skills add MarcSchmidt/europlop-agentic-marketplace --skill how-to-europlop  # one skill
npx skills add MarcSchmidt/europlop-agentic-marketplace -g                      # for your user, not just this project
```

The tool asks which agents to install for; use `-a <agent>` to choose one directly.

## 6. Gemini CLI (native command)

```bash
gemini skills install https://github.com/MarcSchmidt/europlop-agentic-marketplace.git \
  --path plugins/how-to-europlop/skills/how-to-europlop --consent
```

## 7. Manual copy (any tool)

Copy the folder `plugins/how-to-europlop/skills/how-to-europlop/` into your tool's skills folder:

| Tool | Project folder | Personal folder |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| GitHub Copilot (CLI, VS Code) | `.github/skills/` | `~/.copilot/skills/` |
| OpenCode | `.opencode/skills/` | `~/.config/opencode/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |

Many tools also read `.agents/skills/` and `.claude/skills/`. Check your tool's documentation if a
skill doesn't show up.
