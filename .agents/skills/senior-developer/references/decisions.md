# Architectural Decision Records (ADR)

Record every non-obvious architectural or technology decision in `decisions.md` at project root.

## When to Record
Record a decision when:
- Choosing between 2+ viable approaches
- Selecting a library/framework
- Defining API contracts or data models
- Deciding on error handling strategy
- Choosing between trade-offs (consistency vs availability, performance vs readability)

Do NOT record: obvious choices, boilerplate, conventions already in the project's AGENTS.md / CLAUDE.md.

## ADR Format

```markdown
## ADR-NNN: <Title>

**Date:** YYYY-MM-DD
**Status:** Accepted | Superseded by ADR-NNN | Deprecated

### Context
What problem are we solving? What constraints exist?

### Decision
What did we decide?

### Rationale
Why this option over alternatives? Key trade-offs.

### Alternatives Considered
- **Option A**: pros/cons
- **Option B**: pros/cons

### Consequences
What becomes easier? What becomes harder? Any risks?
```

## Example

```markdown
## ADR-001: Use PostgreSQL as primary database

**Date:** 2025-03-01
**Status:** Accepted

### Context
Need persistent storage with complex queries and ACID guarantees.

### Decision
PostgreSQL via SQLAlchemy ORM with Alembic migrations.

### Rationale
Strong typing, JSONB for flexible fields, mature ecosystem, familiar to team.

### Alternatives Considered
- **MongoDB**: flexible schema but weaker consistency guarantees
- **MySQL**: less feature-rich JSONB support

### Consequences
- (+) Full SQL power, migrations trackable in git
- (-) Requires migration for schema changes
```

## Workflow
1. When facing a significant decision, write the ADR BEFORE implementing
2. Commit `decisions.md` with the related feature commit
3. Reference ADR in code comments where the decision manifests: `# See ADR-001`
4. When a decision is superseded, update status — never delete old ADRs
