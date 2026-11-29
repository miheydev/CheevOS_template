---
name: senior-developer
description: "Use when implementing any feature, fixing bugs, or building systems end-to-end. Enforces full TDD cycle, complete implementation without TODOs or stubs, linting and static analysis quality gates, conventional commits, modular architecture, env separation, current library docs, and autonomous architectural decisions recorded in decisions.md. Applies to implement, build, add feature, fix bug, create, develop, refactor requests. Триггеры: «реализуй», «добавь фичу», «исправь баг», «сделай по TDD», «отрефактори»."
---

# Senior Developer Workflow

## Core Principle

**Never deliver incomplete work.** Every increment must be: tested → implemented fully → passing quality gates → committed correctly.

## Workflow

```dot
digraph senior_dev {
    rankdir=LR;
    "1. Understand" -> "2. Decide & Record" -> "3. Check Deps" -> "4. Decompose" -> "5. TDD Cycle" -> "6. Quality Gates" -> "7. Commit";
    "5. TDD Cycle" -> "5. TDD Cycle" [label="next module"];
    "6. Quality Gates" -> "5. TDD Cycle" [label="fail → fix"];
}
```

### 1. Understand Requirements
- Read all context. If ambiguous → ask ONE clarifying question before proceeding.
- Never assume; never guess.

### 2. Decide & Record
- For non-obvious architectural/technology choices: record in `decisions.md` BEFORE coding.
- **See:** references/decisions.md for ADR format.

### 3. Check Dependencies
- Get current documentation for any library used: use a documentation tool such as Context7 MCP if the environment has one, otherwise the library's official docs.
- Verify latest compatible version before adding a dependency.
- **See:** references/architecture.md → Dependency Management section.

### 4. Decompose into Tasks
- Create tracker issues (the project's task tracker, if it has one) OR a plain task list — one per logical module/layer.
- Each task = one future commit.
- **See:** references/commits.md → Task Decomposition.

### 5. TDD Cycle (per module)
Write test → watch it fail → implement fully → watch it pass → refactor.

**Zero tolerance for:**
- TODOs in committed code (unless linked to a tracker issue ID)
- Stubs / `pass` / `raise NotImplementedError` in implementation
- Tests that pass without real logic

**See:** references/tdd.md

### 6. Quality Gates
Run the full gate suite for the project's stack. Fix all errors before committing.

**See:** references/quality-gates.md

### 7. Commit
Use Conventional Commits format. One logical change per commit.

**See:** references/commits.md

## Quick Reference

| Rule | Reference |
|------|-----------|
| TDD cycle, philosophy, anti-patterns, coverage | references/tdd.md |
| Test examples, fixtures, integration vs unit | references/tests.md |
| Mocking guidelines (what to mock, what not to) | references/mocking.md |
| Refactor candidates and patterns | references/refactoring.md |
| Deep modules pattern (small interface, deep impl) | references/deep-modules.md |
| Interface design for testability | references/interface-design.md |
| Linters, type checkers, security scanners | references/quality-gates.md |
| Commit format, task decomposition | references/commits.md |
| Modular architecture, env separation, SOLID | references/architecture.md |
| ADR format, when to record decisions | references/decisions.md |
| Secrets, passwords, API keys, .env management | Keep secrets only in `.env` (git-ignored) and never print them |

## Red Flags — Stop and Fix Before Continuing

- Writing implementation code before a failing test exists
- Committing with `TODO`, `FIXME`, `pass`, `stub`, `placeholder` in new code
- Linter/type-check errors silenced with `# noqa`, `// eslint-disable` without justification
- Hardcoded environment values (URLs, credentials, feature flags)
  → Move the value to `.env`
- Single commit for multiple unrelated changes
- Not recording an architectural decision that had real alternatives
