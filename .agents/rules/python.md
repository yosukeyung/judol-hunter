---
trigger: always_on
---

# Python Best Practices

Follow these guidelines whenever writing, editing, or reviewing Python code in this workspace:

## Typing & Modern Syntax
- Use modern Python syntax (`X | Y` union types, built-in generics like `list[str]` and `dict[str, int]`, `collections.abc` abstractions like `Sequence`, `Mapping`, and `Iterable` for parameters).
- Add explicit type annotations to function parameters, return types, and class attributes. Avoid `Any` when a concrete type, `Protocol`, `TypedDict`, or generic fits.

## Idioms & Module Hygiene
- Prefer `@dataclass(slots=True)` (and `frozen=True` for immutable data) or `NamedTuple` over unstructured dictionaries or positional tuples.
- **Never** pass a `dict` as an argument to another function or across function/class boundaries; pass a `@dataclass(slots=True)` or `NamedTuple` instead. Passing a `dict` internally between methods of the same class (intra-class) is allowed.
- Use `pathlib.Path` instead of `os.path` for filesystem operations.
- Always manage files, network connections, locks, and database sessions with context managers (`with` / `async with`).
- Never use mutable default arguments (`[]`, `{}`); use `None` or `dataclasses.field(default_factory=...)`.
- Avoid module-level side effects on import; guard script execution with `if __name__ == "__main__":`.
- Always keep `__init__.py` files empty (do not add re-exports, package initialization logic, or side effects).

## Error Handling & Logging
- Catch specific exceptions rather than bare `except:` or overly broad `except Exception:`.
- Preserve exception chains with `raise NewError(...) from err`.
- Use the `logging` module rather than `print()` in application and library code.

## Naming, Formatting & Linting
- Follow PEP 8 naming and formatting conventions (`snake_case` for functions/variables, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants).
- Prefix internal functions and classes not meant to be exposed publicly with a single leading underscore (e.g., `_helper_func`, `_InternalClass`).
- Keep imports organized (standard library, third-party, local) and remove unused imports or dead code.
- Always run the project's formatter (e.g., `ruff format`) after adding or modifying code.
- Always run the linter (e.g., `ruff check`) to check for any errors or warnings, and fix all issues found before finishing.
