# Architecture Principles

## Modular, Independent Architecture

Each module must be:
- **Self-contained**: owns its data, logic, and tests
- **Dependency-injected**: no hardcoded external references
- **Interface-driven**: communicate through defined contracts (interfaces/protocols/schemas)
- **Independently testable**: unit-testable without spinning up the full system

```
src/
  module_a/
    __init__.py
    service.py      # business logic
    repository.py   # data access
    models.py       # data types
    tests/
      test_service.py
      test_repository.py
  module_b/
    ...
```

## Environment Separation

**Always maintain two environments:**

| Aspect | Test/Dev | Production |
|--------|----------|------------|
| Config | `.env.test` / `.env.dev` | `.env.prod` / secrets manager |
| Database | Local/docker, ephemeral | Managed, persistent |
| External APIs | Mocked / sandbox endpoints | Real endpoints |
| Logging | DEBUG level, verbose | WARN/ERROR only |
| Migrations | Applied automatically in test | Manual approval |

**Rules:**
- Never hardcode environment-specific values — use env vars
- Test environment must be resettable to known state before each test suite
- Production config never in codebase — use secrets manager (Vault, AWS SSM, etc.)
- Feature flags for gradual rollout

## Dependency Management — Latest Compatible Versions

Before adding any library:
1. Get current docs: a documentation tool such as Context7 MCP if available (`use context7 to find docs for <library>`), otherwise the library's official docs
2. Check latest version: `pip3 index versions <pkg>` / `npm view <pkg> versions`
3. Verify compatibility with existing stack
4. Pin to exact version in lock file (`poetry.lock`, `package-lock.json`, `Cargo.lock`)

**Update policy:** Dependencies updated when:
- Security vulnerability found (immediate)
- New project started (use latest)
- Major feature needed (targeted upgrade)

## SOLID in Practice
- **S**: One reason to change per class/module
- **O**: Extend via new classes, not modifying existing
- **L**: Subclasses honor parent contracts
- **I**: Small, focused interfaces over large ones
- **D**: Depend on abstractions (inject concrete implementations)
