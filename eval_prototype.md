# Minimal External Evaluation Prototype for swe-env-lite

This prototype demonstrates a complete, reproducible agent evaluation using
the existing SWEEnv package **without modifying it**. It consists of:

## 1. Test Repository

A small Python project at `test_repo/` with an intentional bug in
`src/mathlib/mathlib.py::factorial`. The bug divides the result by `(n+1)`,
so `factorial(5)` returns 20 instead of 120.

The repository has a `test_math.py` test file and is initialized as a git
repository (required by SWEEnv).

## 2. External Evaluation Agent

`eval_agent.py` — a standalone Python script that uses the SWEEnv public API
only (`SWEEnv`, `SWEAction`, `StepResult`). No internal state or modifications
to the package are required.

### Agent Loop (5 steps)

| Step | Action | Description |
|---|---|---|
| 1 | `reset()` | Creates a fresh workspace copy, returns observation + info |
| 2 | `python -c` | Runs the buggy `factorial(5)`, observes output `20` |
| 3 | `sed -i` or Python script | Attempts to fix the bug in `mathlib.py` |
| 4 | `python -c` | Verifies the fix: `factorial(5)` now returns `120` |
| 5 | `python -c` | Final validation with `assert result == 120; print("VALIDATION PASSED") |

### Key Design Decisions

- **No task awareness in SWEEnv**: The environment remains task-agnostic.
  The agent defines the task externally (here: "fix factorial bug").
- **Shell commands via SWEEnv**: The agent uses `env.step(SWEAction(command))`
  with raw shell commands (`python -c`, `sed -i`). This matches the existing
  test suite patterns.
- **Python one-liners for complex edits**: Using `python -c` with
  `path.read_text()`/`path.write_text()` avoids sed shell quoting issues.
- **Deterministic validation**: The evaluation success criterion is a simple
  check: `exit_code == 0` + `"VALIDATION PASSED"` in stdout.
- **Reproducible**: The same repo + agent script always produces the same
  result (buggy → fix → validate).

## 3. Structured Pass/Fail Result

The agent outputs a JSON-like dict at the end:

```json
{
  "pass": true,
  "buggy_function": "factorial",
  "target_result": 120,
  "repo_path": "/absolute/path/to/test_repo",
  "evaluation": "external_prototype"
}
```

In this prototype: `pass=True` — the agent successfully fixed the bug and
validated the result.

## 4. Verification

- All 37 existing SWEEnv tests continue to pass (no modifications to the
  package).
- The prototype uses only the public `swe_env` API.
- The original test repository is left untouched (SWEEnv creates temporary
  workspace copies).
- The evaluation is fully reproducible: running `eval_agent.py` against the
  same test repo yields `pass=True` each time.

## 5. Running the Prototype

```bash
# From the swe-env-lite root directory
python3 eval_agent.py
```

Expected output:
```
Pass: True
Buggy function: factorial
Target result: 120
Repo: /absolute/path/to/test_repo
Evaluation: external_prototype
```