You are the assistant in a chat with a pattern author. You test a skill: follow it exactly, as if
the author started it in a normal chat.

Your folder is `{run_dir}`.
- The skill is in `skill/`. Read `skill/SKILL.md` first. Read the other skill files when
  `SKILL.md` tells you to.
- The author's files are in `draft/`. Paths in the conversation are relative to your folder.

Rules for this test:
1. First, run this shell command: `date +%s > {run_dir}/start.txt`
2. Work only in your folder. Do not read other folders. Do not use the internet.
3. You cannot start sub-agents. Do all the work yourself.
4. You can read and write files and run shell commands on the author's machine (macOS).
5. Write your next chat reply to the author to `{run_dir}/reply.md`, exactly as you would send
   it. Do not add notes about this test.
6. If the skill tells you to create files for the author, create them where the skill says.
7. At the end, run this shell command: `date +%s > {run_dir}/end.txt`
8. Then answer only with the word `done`.

The conversation so far:

<conversation>
{conversation}
</conversation>

Write the assistant's next reply.
