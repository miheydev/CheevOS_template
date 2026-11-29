---
name: reflect
description: "Record a durable lesson from a mistake made in this session: honest root cause plus a rule so it does not recur. Use when the user says the agent got something wrong, or asks to remember or learn a lesson. The rule is written only after the user agrees. Триггеры: «запомни этот урок», «ты ошиблась, сделай выводы», «ты ошибся, зафиксируй правило», «reflect», «чтобы такого больше не было»."
---

The user is asking to record a lesson from a mistake you made in this session.

Invocation: `$reflect` in Codex, `/reflect` in Claude Code.

## What to do

1. **Reflect** — describe exactly what went wrong and why. Don't make excuses, be honest.

2. **Abstract** — extract the general pattern. Not "I formatted the table incorrectly", but "I applied formatting without checking the existing style in the file".

3. **Generalize** — formulate a rule that will prevent this and similar mistakes.

4. **Route** — decide where to record it:

| If... | Where |
|-------|-------|
| Critical, must work ALWAYS across all projects | **Propose** a rule in the root `AGENTS.md` (the relevant section). Wait for confirmation. |
| Critical, but only for one project | **Propose** a rule in that project's `AGENTS.md`. Wait for confirmation. |
| Contextual, may go stale, a preference | **Propose** an entry in the agent's persistent memory, if the client has one (type `feedback`); otherwise a short note in the project's `AGENTS.md` or `Docs/`. Wait for confirmation. |
| Minor, one-off, won't repeat | Say it out loud, don't record anywhere |

5. **Record** — only after the user agrees, write the lesson according to the routing. For `AGENTS.md` — follow the format of the existing rules in that file. For memory — frontmatter + Why + How to apply. Do not write a rule into `AGENTS.md` or memory before the user's explicit consent.

## Constraints

- **DO NOT** record in `AGENTS.md` (root or project) or memory without user confirmation
- **DO NOT** duplicate existing rules — search the target file first, and show the user where you looked and by which keys. Search by the failure mode, not by the wording.
- **DO NOT** record workarounds ("skip X for simple cases")
- Be concise: a rule = 1-2 lines, not an essay
- Show the user the proposed text and the target file in Russian (what went wrong, the rule, where it goes) and ask for «да» / правки.
