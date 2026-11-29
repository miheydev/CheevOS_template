---
name: checkpoint
description: "Pre-compact checkpoint: audit the current session for decisions, status changes and facts that live only in chat, save them into the right project files, then tell the user it is safe to compact or start a new chat. Use before compacting or clearing context. Триггеры: «чекпоинт», «ужимаю контекст», «всё ли сохранено?», «подготовь к компакту», «сохрани контекст перед компактом», «checkpoint»."
---

# Skill: checkpoint

> Everything worth more than this session must survive it. This skill audits the conversation, saves what's missing, and only then green-lights compaction.
> The agent cannot compact or clear its own context — the final step is always "готово" and the user runs it: `/compact` in Claude Code, or starts a new chat in Codex (see skill `context-management`).

Invocation: `$checkpoint` in Codex, `/checkpoint` in Claude Code.

## Triggers

- "checkpoint"
- "ужимаю контекст" / "хочу ужать контекст"
- "всё ли сохранено?"
- "подготовь к компакту"
- "сохрани контекст перед компактом"

## Phase 1 — Inventory the session

Build a list of everything from THIS session that has lasting value:

1. **Decisions** — anything the user decided (naming, pricing, architecture, scope, "делаем так"). Include decisions that REVERSED earlier ones.
2. **Status changes** — stages closed/opened, gates passed, what the NEXT step is.
3. **New facts** — requisites, contacts, credentials-adjacent info (paths only, never secrets), client facts, terminology rules.
4. **Artifacts created/edited** — files that are the work product (these are already durable; list them for the report).
5. **Lessons / preferences** — corrections the user gave about HOW to work (candidates for persistent memory or project rules, not for project content files).

## Phase 2 — Check each item has a durable home

Routing rules:

| Item type | Durable home |
|---|---|
| Project decisions, stage status, next steps | The project's `plan.md` / status doc (create a «Статус» section if missing) |
| Texts, formulations approved by the user | The project's content source files |
| Design decisions | The project's design-system / spec doc |
| Client deal work | The deal's card and changelog in the CRM folder, if the project keeps them (see the project's `AGENTS.md`) |
| Terminology rules | Note in the content source + project plan |
| How-to-work lessons, user preferences | Persistent memory of the client, if it has one; otherwise propose a rule in `AGENTS.md` (skill `reflect`, only with the user's consent) — NOT project content files |
| Session-only noise (debug paths, dead ends) | Nowhere — deliberately dropped |

An item counts as saved only if a person opening the file cold would understand it without this chat.

## Phase 3 — Save the gaps

- Update existing docs, don't create parallel ones (check for an existing file first).
- Convert relative dates to absolute.
- Keep the file's existing language and format.
- Never paste chat transcript — save the decision, not the discussion.

## Phase 4 — Self-check and report

List every inventory item with status (уже было / досохранила в <file> / отброшено как шум). Then report to the user in Russian:

```
Чекпоинт готов:
- <решение> → <файл> (обновила / уже было)
- ...
Отброшено как сессионный шум: <...>
Незакоммиченные файлы: <да/нет> — предложить скилл sync-all, если работа ценная.
Можно ужимать контекст: /compact в Claude Code или новый чат в Codex.
```

If nothing was missing — say so in one line and green-light compaction immediately; do not invent work.

## Related

- Skill `context-management` — when to compact/clear at all
- Skill `sync-all` — commit and push all repositories if the session produced valuable files
- Skill `reflect` — record a lesson from a mistake
