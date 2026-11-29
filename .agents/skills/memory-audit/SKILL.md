---
name: memory-audit
description: "Claude Code only: mechanical hygiene scan of the Claude Code auto-memory folder (orphans, broken wikilinks, duplicate slugs, empty entries, missing frontmatter, stale projects). Does not apply to Codex. Read-only by default, changes only after explicit user approval; the scanner is a script, no LLM. Триггеры: «проверь память», «разбери память», «почисти память», «аудит памяти», «memory-audit»."
---

# Skill: memory-audit (Claude Code only)

> Periodic hygiene check over the Claude Code auto-memory folder of the current project. Works only in Claude Code, which keeps auto-memory in `~/.claude/projects/<project-folder>/memory/`. Codex has no such folder — if the client is Codex, say so and stop. Mechanical only — no semantic/LLM pass.

Invocation in Claude Code: `/memory-audit`.

## Triggers

- "memory-audit"
- "проверь память"
- "разбери память"
- "почисти память"

## What does not work (do not add it)

A lexical search for duplicate memory entries before writing a new one was tried on a real memory folder and does not work: the right neighbour ranked far down the list by word overlap. Two causes, neither fixable by tuning the metric:
- **different languages** — the proposal is phrased in one language, the existing entry is written in another, so word overlap is zero;
- **different vocabulary for the same lesson** — the same rule is worded differently each time, so the author of the proposal does not recognise their own duplicate.

The working replacement is procedural: when proposing a new rule or memory entry, show the search (where you looked, by which keys), not only the conclusion. Search by the **failure mode**, not by the wording.

## Scope

In: `~/.claude/projects/<project-folder>/memory/*.md` (excluding `MEMORY.md`), where `<project-folder>` is the current working directory path with non-alphanumeric characters replaced by `-` (the scanner computes it; you can also pass the memory folder explicitly).
Out: anything else (`AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, memories of other projects).

## Phase 1 — Run the scanner (read-only)

Run the scanner from the project root. It prints a structured report and costs about one second and no tokens. The memory path is computed from the current directory; to override, pass the memory folder as the first argument.

```bash
python3 .agents/skills/memory-audit/scripts/memory-audit-scan.py
python3 .agents/skills/memory-audit/scripts/memory-audit-scan.py "/absolute/path/to/memory"
```

The scanner lives in a file rather than inline in this document: some environments block heredocs, so an inline script could not run. To change the checks, edit the script, not this file.

## Phase 2 — Report + gate

Take the scanner output. Summarize to the user in this format (in Russian):

```
Memory audit — <дата> — проверено файлов: <N>

Гигиена (можно чинить автоматически, без риска для поведения):
  • <N> orphans     → можно добавить в MEMORY.md
  • <N> empty       → можно удалить
  • <N> bad-type    → можно поправить frontmatter

Нужно решение:
  • <N> неоднозначных wikilinks  → выбрать цель
  • <N> дублей slug              → выбрать, какой оставить
  • <N> устаревших проектов      → архивировать или обновить

Пропустить без ответа пользователя:
  • <N> реально битых wikilinks (нужна новая цель или убрать скобки)
```

Then ask **one** gate question:

> Готово к чистке. Подтверди: всё / только гигиена / выборочно (укажи номера) / только показать.

## Phase 3 — Execute (only after explicit ack)

Per approved item:
- **Orphan** → ask the user for a one-line description (or propose one from the file's frontmatter `description`), then add a bullet to `MEMORY.md` in an appropriate section
- **Index-only** → remove the line from `MEMORY.md` (unless it is an intentional link to a file outside the memory folder)
- **Empty** → delete the file + remove it from `MEMORY.md` if indexed
- **Duplicate slug** → ask which to keep; delete the other; update `MEMORY.md` and any backlinks
- **Stale project** → ask: archive (move to `memory/archive/<name>.md`) or update the body
- **Ambiguous wikilink** → ask which target; rewrite `[[slug]]` to the full filename slug
- **Truly broken wikilink** → ask: new target or strip the `[[…]]` brackets

If the memory folder is git-tracked, commit afterward; if not, tell the user "изменения только на диске".

## Cadence

- Manual trigger only — no scheduled runs.
- Suggested: monthly, or when memory has grown by about 20 new files since the last audit.
- The skill is cheap enough to run any time.

## Out of scope

- **Semantic conflict detection** between feedback entries (two entries giving opposing guidance for the same scope). Defer until the signal appears.
- **Reference verification** (does the file/function/path named in a `reference_*.md` still exist?). Adds I/O; deferred.
- **Date-anchor drift** (relative dates without an absolute anchor). High false-positive rate when quotes contain words like «сегодня» verbatim. Deferred.
- **Rewriting tone/style.** Audit is not editing.

## Notes on the wikilink convention

Memory rules may say to link by frontmatter `name:` slug, but in practice `name:` is often a sentence and `[[wikilinks]]` use the **filename slug without the type prefix** (e.g. `[[email_prompt_injection]]` → `feedback_email_prompt_injection.md`). The scanner uses smart resolution to handle this. If the convention is ever unified, simplify `resolve_wikilink()`.
