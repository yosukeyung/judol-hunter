---
trigger: always_on
---

# Code Style & Readability

Follow these guidelines whenever writing, editing, or reviewing code in this workspace:

## Structure & Functions
- Always place the dominant, primary, or most versatile function at the top of a module or class, before any supporting, specialized, or helper functions.
- Always prioritize code quality and readability over clever or overly dense single-line style (avoid nested comprehensions, chained ternaries, or compact one-liners when multi-line code with clear variable names is easier to read and maintain).
- Keep functions thin, focused, and adhering to the Single Responsibility Principle (one function, one clear responsibility).
- Always use guard clauses and early returns to handle invalid inputs, edge cases, and preconditions at the top of a function—keep the happy path flat with shallow nesting and avoid unnecessary `else` blocks after `return` or `raise`.

## Documentation & Comments
- Write concise docstrings for public modules, classes, and functions describing intent, parameters, return values, and raised exceptions.
- Do **not** comment on everything or narrate obvious code; only add comments to explain complex logic, non-obvious decisions, or invariants—describing **how** and **why**, not **what**.
