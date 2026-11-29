---
name: context-management
description: "Context checkpoints and cleanup in long sessions: what to save before compacting or starting a new chat, which commands exist in Codex and Claude Code, how to keep a session focused. Use when the session gets long, before compacting or clearing, or when the user asks about context limits. Триггеры: «контекст кончается», «длинная сессия», «когда ужимать контекст», «начать новый чат», «что сохранить перед компактом»."
---

# Context Management

## Check the runtime first

Identify the current client (Codex Desktop, Codex CLI, or Claude Code). Context capacity and account usage limits are different things; do not infer either from a turn count or from another client's settings. Check the current client's status and available commands before recommending cleanup.

## Preserve progress before cleanup

Before compaction or a new chat, save decisions, completed work, unresolved issues, and the next step in the existing task artifact (plan or status file of the project). Include links to the relevant files and to the tracker task, if the user has one. Preserve unsaved user edits. A summary or a hook is not a substitute for saving the material itself. The skill `checkpoint` does this audit step by step.

After a major completed block, suggest compaction if the objective continues, or a fresh chat for an unrelated project. The user decides. Do not interrupt a chain of small questions or require cleanup after an arbitrary number of files or turns.

## Commands by client

**Claude Code:** `/compact` (summarize the current conversation), `/clear` (start from an empty conversation), `/context` (see what fills the context window).

**Codex:** there is no `/context`. The equivalent of clearing is to start a new chat — and first save everything important to files (see above). The [official developer-command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) documents CLI `/status` (session/context information), `/compact` (summarize the current chat), and `/new` or `/clear` (start a fresh chat). Confirm availability in the installed client; do not execute a chat reset on the user's behalf without their request. Codex Desktop has its own command surface: check the composer/menu instead of assuming the CLI set is available. Do not recommend `/context` or Claude settings as Codex controls.

## Claude Code settings and hooks

Auto-compaction thresholds in Claude Code settings and save-reminder hooks are Claude-specific; they are not Codex settings and not a verified universal threshold. Check the actual Claude Code version, settings, environment overrides, and hook registration before relying on them. This procedure does not change those files. Do not carry fixed turn-count thresholds or cost multipliers into another runtime unless a controlled comparison in that runtime establishes them.

## Working discipline

- Keep roughly 2–3 related tasks in a session. For a longer assignment, maintain the task list and statuses in an existing plan file; do not split a continuing objective mechanically.
- Read economically: locate the relevant section, read it completely, and reread only when the source changed or the task needs it. Use the tools available in the current runtime rather than requiring legacy tool names.
- Delegate to subagents only when the user's request and the current runtime permit it; file count and size do not authorize subagents. Use only models actually available in that runtime. Workers save their artifacts to files; voice-sensitive writing or work needing the conversation history stays in the main session.
- Save each completed block to its artifact. Commit only when project rules and existing authorization permit it (skill `sync-all` for committing everything). Do not claim a token or cost saving without a comparable measurement and a check of the task result.
