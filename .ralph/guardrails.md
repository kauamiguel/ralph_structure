# Ralph Guardrails (Signs)

> Lessons learned from past failures. READ THESE BEFORE ACTING.

## Core Signs

### Sign: Read Before Writing
- **Trigger**: Before modifying any file
- **Instruction**: Always read the existing file first
- **Added after**: Core principle

### Sign: Test After Changes
- **Trigger**: After any code change
- **Instruction**: Run tests to verify nothing broke
- **Added after**: Core principle

### Sign: Commit Checkpoints
- **Trigger**: Before risky changes
- **Instruction**: Commit current working state first
- **Added after**: Core principle

---

## Learned Signs

### Sign: AsyncSession.delete is awaitable
- **Trigger**: Deleting ORM instances with SQLAlchemy 2 `AsyncSession`
- **Instruction**: Use `await session.delete(instance)` then `await session.commit()` — not a synchronous `session.delete` call
- **Added after**: Label delete appeared to succeed but row remained; pytest expected 404 after DELETE

