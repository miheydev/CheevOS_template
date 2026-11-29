---
name: sync-all
description: "Commit and push every git repository found inside the workspace folder (root and subfolders up to two levels deep) in one pass, bottom-up, with secret and .gitignore checks and without force-push. Use when the user wants to sync, commit or push all work across projects at once. Триггеры: «синхронизируй всё», «закоммить и запушь все репозитории», «sync-all», «запушь всё», «сохрани работу в git»."
---

Commit and push all changes across all git repositories in the workspace.

Invocation: `$sync-all` in Codex, `/sync-all` in Claude Code. If the user's request names specific repositories or a scope, limit the run to them.

## Discover repositories

1. Take the workspace root (the folder the session started in).
2. Find every git repository: the root itself plus subfolders at the first and second level that contain their own `.git` (folder or file). Do not descend deeper and do not scan `node_modules`, `.venv`, build or cache folders.
3. Treat each repository as independent. Nested repositories are usually not submodules of the parent and are often ignored by the parent's `.gitignore` — check each one separately.
4. Print the list (path, branch, has remote or not) before changing anything.

## Order of operations

Go **bottom-up**: deepest repositories first, then their parents, the root last. This way a parent that tracks a child (submodule pointer) is committed after the child.

If a repository has its own `AGENTS.md` / `CLAUDE.md` with commit rules (for example, a folder that must never be bulk-committed), follow those rules over this skill and list the skipped changes for the user instead of committing them.

## Per repository

1. If the repository has a remote: `git pull --rebase --autostash` first, to absorb upstream changes before adding local commits. Skip for repositories without a remote.
2. `git status --short` — if empty, move on to the next repository.
3. **Do not touch `INBOX/`** — incoming files are processed by a separate workflow, never commit them as part of a sync.
4. **Stale backups:** if the working tree holds `*.bak*` / `*.orig` files, list them and offer to delete them before committing. Never commit them.
5. **Before committing, check `.gitignore` and secrets:**
   - `.env`, `.env.*`, credentials, key files, tokens, session strings and personal data must be ignored or must not be staged. Check that `.gitignore` covers them before `git add`.
   - Review `git diff --stat` and the list of untracked files. If something looks like a secret, stop for that repository, do not commit it, and report it to the user immediately (name the file, never print the secret).
   - Never use `git add -A` / `git add .` blindly in a repository where you have not looked at the status list.
6. Look at the scope of changes. If they are heterogeneous (different projects, clients, topics) — split into **multiple commits** by topic. If homogeneous — one commit.
7. For each group: `git add <paths>` → `git commit -m "<meaningful message>"`.
8. If the repository has a remote — `git push`. If the push is rejected: `git fetch`, `git pull --rebase`, resolve or report conflicts, retry (up to 3 attempts). If a conflict cannot be resolved safely — stop for that repository, leave it as is, and report the files in conflict.
9. **Never force-push** (`--force`, `--force-with-lease`, `+branch`), never rewrite published history, never skip hooks with `--no-verify` unless the user explicitly asks.

## Commit message rules

- Language and style: follow the previous commits of that repository (`git log --oneline -10`).
- Use a short prefix if the repository uses them (`sync:`, `feat:`, `fix:`, `chore:`, `docs:`).
- **No** `Co-Authored-By` lines and no mentions of the AI tool or model in commit messages.
- Plain single-line `git commit -m "…"`. Avoid heredocs and `$()` command substitution — some environments cannot verify them and prompt every time. For a multi-line message repeat `-m`.
- Use `git -C "/absolute/path/to/repo" …` instead of `cd … && git …`.

## After child repositories

If after commits in nested repositories the pointers in a parent have shifted (submodules), commit that as a separate commit, e.g. `sync: update submodule pointers`.

A repository without a remote: commit only, no push — and say so in the report.

## Final report

Short table in Russian: репозиторий → что сделано → запушено / только локально / пропущено (причина). Separately list: files skipped because of possible secrets, stale backups found, conflicts left for the user.
