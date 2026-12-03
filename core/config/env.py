import os
from pathlib import Path

from dotenv import dotenv_values


class EnvReader:
    """Reads configuration values from os.environ with optional .env fallback."""

    def __init__(self, env_file: Path | None) -> None:
        self._file_values: dict[str, str | None] = (
            dotenv_values(env_file)
            if env_file is not None and env_file.is_file()
            else {}
        )

    def get_str(self, key: str, default: str = "") -> str:
        """Return string value from environment, .env file, or default."""
        if key in os.environ:
            return os.environ[key]

        file_value = self._file_values.get(key)
        if file_value is None:
            return default

        return file_value

    def get_int(
        self,
        key: str,
        default: int,
        *,
        min_value: int | None = None,
        max_value: int | None = None,
    ) -> int:
        """Return validated integer value from environment, .env, or default."""
        return self._parse_number(
            key,
            default,
            int,
            "an integer",
            min_value=min_value,
            max_value=max_value,
        )

    def get_float(
        self,
        key: str,
        default: float,
        *,
        min_value: float | None = None,
        max_value: float | None = None,
    ) -> float:
        """Return validated float value from environment, .env, or default."""
        return self._parse_number(
            key,
            default,
            float,
            "a number",
            min_value=min_value,
            max_value=max_value,
        )

    def _parse_number[T: (int, float)](
        self,
        key: str,
        default: T,
        parser: type[T],
        type_label: str,
        *,
        min_value: T | None = None,
        max_value: T | None = None,
    ) -> T:
        raw_value = self.get_str(key, "")
        if not raw_value:
            return default

        try:
            parsed = parser(raw_value)
        except ValueError as err:
            raise ValueError(
                f"Environment variable {key} must be {type_label}, got {raw_value!r}."
            ) from err

        if min_value is not None and parsed < min_value:
            raise ValueError(
                f"Environment variable {key} must be >= {min_value}, got {parsed}."
            )
        if max_value is not None and parsed > max_value:
            raise ValueError(
                f"Environment variable {key} must be <= {max_value}, got {parsed}."
            )

        return parsed
