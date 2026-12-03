---
trigger: always_on
---

# Testing Guidelines

Follow these guidelines whenever adding or modifying code in this workspace:

## Always Write Tests
- Always write test cases for any new functionality, bug fix, or behavior change you implement.
- Cover the main happy path, boundary/edge cases, and expected error or failure conditions.
- Keep tests focused, deterministic, and independent of external state (mock or stub external network, filesystem, or database calls in unit tests).

## Mirrored Directory Structure
- Place all tests under a top-level `tests/` directory that mirrors the original project's package and directory layout.
- Name test files `test_<module>.py` matching the source module (e.g., `core/parser/url.py` -> `tests/core/parser/test_url.py`).
- Preserve package structure with `__init__.py` files where needed so imports and test discovery stay clean.

## Verification
- Always run tests via `uv run pytest` after making any code changes and confirm that all tests pass before finishing.
- Re-run the tests after your final edit—do not consider a task complete if any test fails or has not been verified against the latest changes.
- If a test fails, investigate and fix the failure (or update outdated tests when behavior intentionally changed) and re-run until the test run succeeds.
