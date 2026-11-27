"""
Minimal external evaluation agent for swe-env-lite.

Demonstrates a complete, reproducible agent evaluation using SWEEnv
without modifying the package. Uses Python one-liners and shell commands
compatible with the SWEEnv execution environment.
"""

import shlex
import sys
from pathlib import Path

from swe_env import SWEEnv
from swe_env.types import SWEAction, StepResult

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

TEST_REPO = Path("/home/karthik/Documents/Codes/swe-env-lite/test_repo")
"""Path to the test repository with intentional bug."""

BUGGY_FUNCTION = "factorial"
"""Name of the buggy function to fix."""

TARGET_RESULT = 120
"""Expected correct result for factorial(5)."""

MAX_AGENT_STEPS = 5
"""Maximum steps for the agent loop."""


def py(code: str) -> str:
    """Construct a python -c command for SWEEnv.

    Uses the same pattern as the existing test suite.

    Args:
        code: Python code to execute (will be shlex.quoted).

    Returns:
        A shell-ready python -c command string.
    """
    return f"{shlex.quote(sys.executable)} -c {shlex.quote(code)}"


# ---------------------------------------------------------------------------
# Agent strategy
# ---------------------------------------------------------------------------

def agent_strategy(env: SWEEnv, max_steps: int = MAX_AGENT_STEPS) -> bool:
    """Run the agent loop.

    The agent:
    1. Resets the environment and observes the workspace.
    2. Runs the buggy function to observe current behavior.
    3. Attempts to fix the bug using a Python one-liner.
    4. Verifies the fix by running factorial(5).
    5. Returns True if the fix is validated.

    Returns:
        bool: Whether the fix looks successful.
    """
    # Step 1: Reset and observe
    observation, info = env.reset()
    workspace = Path(info["workspace_path"])
    print(f"\n=== Agent starting ===")
    print(f"Workspace: {workspace}")
    print(f"Initial workspace entries: {observation.stdout.strip()}")

    # Step 2: Run the buggy function to observe current behavior
    print("\n--- Running buggy function ---")
    code = (
        f"import sys; sys.path.insert(0, '{workspace}/src'); "
        f"from mathlib.mathlib import factorial; "
        f"result = factorial(5); print(result)"
    )
    cmd = py(code)
    print(f"Command: {cmd}")
    result_step: StepResult = env.step(SWEAction(cmd))
    print(f"Exit code: {result_step.observation.exit_code}")
    print(f"Stdout: {result_step.observation.stdout.strip()}")
    print(f"Stderr: {result_step.observation.stderr.strip()}")
    print(f"Reward: {result_step.reward}")

    if result_step.reward == 0.0:
        print("INFO: Command succeeded (unexpected for buggy code).")
    else:
        print("INFO: Command failed as expected (buggy code).")

    # Step 3: Attempt to fix the bug using a Python one-liner
    print("\n--- Attempting fix ---")
    fix_code = (
        f"import sys\n"
        f"from pathlib import Path\n"
        f"path = Path('{workspace}/src/mathlib/mathlib.py')\n"
        f"content = path.read_text()\n"
        f"content = content.replace('return result // (n + 1)', 'return result')\n"
        f"path.write_text(content)"
    )
    print(f"Command: {py(fix_code)}")
    fix_result: StepResult = env.step(SWEAction(py(fix_code)))
    print(f"Exit code: {fix_result.observation.exit_code}")
    print(f"Stdout: {fix_result.observation.stdout}")
    print(f"Stderr: {fix_result.observation.stderr}")
    print(f"Reward: {fix_result.reward}")

    if fix_result.reward == -1.0:
        print("WARNING: Fix command failed. Aborting.")
        return False

    # Step 4: Verify the fix by running factorial(5)
    print("\n--- Verifying fix ---")
    code = (
        f"import sys; sys.path.insert(0, '{workspace}/src'); "
        f"from mathlib.mathlib import factorial; "
        f"result = factorial(5); print(result)"
    )
    cmd = py(code)
    print(f"Command: {cmd}")
    verify_step: StepResult = env.step(SWEAction(cmd))
    print(f"Exit code: {verify_step.observation.exit_code}")
    print(f"Stdout: {verify_step.observation.stdout.strip()}")
    if verify_step.observation.stderr:
        print(f"Stderr: {verify_step.observation.stderr.strip()}")

    # Step 5: Final validation - check that factorial(5) = 120
    print("\n--- Final validation ---")
    code = (
        f"import sys; sys.path.insert(0, '{workspace}/src'); "
        f"from mathlib.mathlib import factorial; "
        f"result = factorial(5); "
        f"assert result == {TARGET_RESULT}; "
        f"print('VALIDATION PASSED')"
    )
    cmd = py(code)
    print(f"Command: {cmd}")
    validation_step: StepResult = env.step(SWEAction(cmd))
    print(f"Exit code: {validation_step.observation.exit_code}")
    print(f"Stdout: {validation_step.observation.stdout.strip()}")
    if validation_step.observation.stderr:
        print(f"Stderr: {validation_step.observation.stderr.strip()}")

    # Determine success based on validation result
    # The validation command prints "VALIDATION PASSED" after asserting result == TARGET_RESULT
    validation_success = (
        validation_step.observation.exit_code == 0
        and "VALIDATION PASSED" in validation_step.observation.stdout
    )
    print(f"\n=== Validation result: {'PASS' if validation_success else 'FAIL'} ===")
    return validation_success


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    """Run the evaluation agent."""
    print("=" * 60)
    print("SWEEnv External Evaluation Prototype")
    print("=" * 60)

    # Validate repo exists
    if not TEST_REPO.is_dir():
        print(f"ERROR: Test repository not found at {TEST_REPO}")
        return 1

    # Run the agent
    with SWEEnv(repo_path=TEST_REPO, max_steps=MAX_AGENT_STEPS) as env:
        success = agent_strategy(env, max_steps=MAX_AGENT_STEPS)

    # Structured result
    result = {
        "pass": success,
        "buggy_function": BUGGY_FUNCTION,
        "target_result": TARGET_RESULT,
        "repo_path": str(TEST_REPO),
        "evaluation": "external_prototype",
    }

    print("\n" + "=" * 60)
    print("EVALUATION RESULT")
    print("=" * 60)
    print(f"Pass: {result['pass']}")
    print(f"Buggy function: {result['buggy_function']}")
    print(f"Target result: {result['target_result']}")
    print(f"Repo: {result['repo_path']}")
    print(f"Evaluation: {result['evaluation']}")
    print("=" * 60)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())