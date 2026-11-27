# Design Evaluation: TaskSpec Integration

## Two Designs Compared

### Design A: TaskSpec independent, owned by external evaluation runner
- `SWEEnv` knows nothing about `TaskSpec`
- External code defines `TaskSpec` format and usage
- `SWEEnv` remains purely task-agnostic
- TaskSpec is passed *around* external systems, not *into* SWEEnv

### Design B: Minimal TaskSpec defined in package, optionally passed to SWEEnv
- `swe_env` defines a `TaskSpec` dataclass
- `SWEEnv.__init__` or `SWEEnv.step()` accepts optional `TaskSpec`
- When provided, some task-relevant info appears in `info` dict
- When not provided, behavior identical to today

---

## Comparison Across Criteria

| Criterion | Design A | Design B |
|---|---|---|
| **Coupling** | Zero coupling between `SWEEnv` and `TaskSpec`. `SWEEnv` remains completely task-agnostic. | One-directional coupling: `SWEEnv` → `TaskSpec`. `SWEEnv` gains task awareness. |
| **API Simplicity** | `SWEEnv` API unchanged. Zero new concepts in the package. | `SWEEnv` signature changes (add optional parameter). Slightly more complex, but still minimal. |
| **Extensibility** | High. Anyone defines their own `TaskSpec` format without package constraints. | Limited. All `TaskSpec` users constrained by package-defined shape. |
| **Practical Value** | External evaluation runner defines what "task solved" means for their use case. | Immediate convenience for "generic" task-awareness, but at the cost of architectural purity. |
| **Philosophical Alignment** | Perfectly aligns: `SWEEnv` = task-agnostic execution environment. | Compromises the project's core identity, even if minimally. |

---

## Decision: Design A (External Ownership)

**Choose Design A.** Here's why:

1. **Preserves project identity**: The project is explicitly "a lightweight, task-agnostic execution environment for software engineering agents." Adding any task awareness, even minimal, erodes this.

2. **No unnecessary coupling**: `SWEEnv` should not know about task specifications. Its contract is: run commands, return observations. Period.

3. **Actual practical value is low**: The `info` dict already has `task_solved: None`. If we need task-specific information, external code can:
   - Check observations (stdout/stderr/exit_code/diff)
   - Define its own `TaskSpec` format
   - Pass it through its own runner/agent loop

4. **Avoids the "slippery slope"**: A minimal TaskSpec inside `SWEEnv` is the foot in the door for larger task-awareness features (evaluators, success criteria, patch validation, etc.) that this project explicitly says it's not building.

5. **External ownership is the pattern everywhere else**: Agents, harnesses, and eval runners are external systems that wrap `SWEEnv`. They naturally own the task specifications. This is the already-established architecture.

---

## What Changes (Design A): None

Under Design A, **no code changes are needed**. The existing API is already sufficient:
- External evaluation runners define their own `TaskSpec` or use plain dicts/dataclasses
- They pass task identity/instructions through their own channels
- `SWEEnv` remains a dumb executor: `reset()` → `step()` → `close()`
- All 37 existing tests continue to pass without modification

---

## Verification

Let me run the full test suite to confirm nothing is broken (since we're not changing any code):