---
trigger: always_on
---

# Package Management

Always use `uv` as the sole Python package and environment manager in this workspace:

- **Use `uv` exclusively** for managing dependencies, virtual environments, Python versions, and running commands (`uv add`, `uv remove`, `uv sync`, `uv lock`, `uv run`, `uvx`).
- **Never use other package or environment managers**, including `pip`, `pip3`, `conda` (Anaconda/Miniconda/Mamba), `poetry`, `pipenv`, `easy_install`, or `python -m venv` / `virtualenv`.
- Always execute project scripts, tests, linters, and formatters through `uv` (e.g., `uv run pytest`, `uv run ruff check`, `uv run ruff format`, `uv run python ...`) rather than invoking a global or manually activated Python environment.
- Manage all project dependencies in `pyproject.toml` and `uv.lock` via `uv` commands rather than `requirements.txt` or `environment.yml`.
