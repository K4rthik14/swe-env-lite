# Engineering Report: TaskSpec Design Decision

## Decision: External Ownership (Design A)

**Chosen design**: TaskSpec exists independently, owned by the external evaluation runner. `SWEEnv` knows nothing about it.

**Rejected design**: Minimal TaskSpec defined in the package, optionally passed to `SWEEnv`.

## Rationale

The project's core identity is **minimal, task-agnostic execution environment**. Adding any task awareness — even a minimal `TaskSpec` inside `SWEEnv` — would:

1. **Erode the project's philosophical foundation**. The README and documentation explicitly state this is not an eval harness, not a benchmark, and not task-aware. Introducing TaskSpec creates a "foot in the door" for larger task-awareness features that conflict with this mission.

2. **Add unnecessary coupling**. `SWEEnv`'s contract is: run commands, return observations. Its only reason to know about tasks would be convenience, which the engineering philosophy explicitly warns against ("Do not introduce abstractions merely because they might be useful someday").

3. **Actual practical value is negligible**. The `info` dict already contains `task_solved: None`. External evaluation runners already have their own task definitions, identifiers, and success criteria. They don't need the package to define a `TaskSpec` for them.

4. **External ownership is the natural pattern**. Agents, harnesses, and eval runners are by definition external systems that wrap `SWEEnv`. They naturally own task specifications, prompts, success criteria, and evaluation logic. This project's architecture already assumes that boundary.

5. **Zero code changes required**. The existing API is fully sufficient. No new dependencies, no new types, no API modifications.

## What Changed (or Didn't)

**No code was modified.** The existing 37 tests continue to pass without any changes:

```
python3 -m pytest  => 37 passed in 6.55s
```

**Files affected**: None. The repository remains in its original state.

## Design Rationale Summary

| Consideration | Resolution |
|---|---|
| Project identity | Preserve "task-agnostic execution environment" |
| Coupling | Keep SWEEnv completely task-agnostic |
| Practical value | External runners define their own TaskSpec |
| Architectural boundaries | Environment ↔ Runner separation is clean and intentional |
| Test impact | No tests need modification (37/37 pass) |
| Future extensibility | External systems can define any TaskSpec shape they want |

## Remaining Limitations (by Design)

These are intentional and preserved:

- **No task success evaluation**. Reward is `0.0`/`-1.0` based solely on exit code.
- **No task-specific observability**. `task_solved: None` always in info dict.
- **No evaluator integration**. The environment has no concept of "task passed/failed beyond exit status."
- **No task ID, instructions, or revision tracking**. These are external concerns.

## Recommended Next Steps

If task-aware evaluation is needed, the correct pattern is:

1. **External evaluation runner** defines its own `TaskSpec` or use plain data structures
2. **Runner manages the task lifecycle** (identity, instructions, success criteria)
3. **Runner interacts with SWEEnv** via the existing API: `reset()`, `step()`, `close()`
4. **Runner interprets observations** to determine task success/failure

This keeps `SWEEnv` pure and simple, while evaluation intelligence lives where it belongs: in the evaluation infrastructure, not the execution environment.

---
*Report generated from repository at `/home/karthik/Documents/Codes/swe-env-lite`. All 37 tests pass. No code modifications were made.*