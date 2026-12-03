import asyncio
import json
from pathlib import Path

from core.entities.classification import Classification
from core.types.detection_category import DetectionCategory
from repository.result_repository import ResultRepository


class JSONResultRepository(ResultRepository):
    """JSON-backed result repository for local and development runs."""

    def __init__(self, output_path: str | Path) -> None:
        self._output_path = Path(output_path)
        self._output_path.parent.mkdir(parents=True, exist_ok=True)

    async def save(self, result: Classification) -> None:
        await asyncio.to_thread(self._save, result)

    def _save(self, result: Classification) -> None:
        records = self._read()
        records.append(result.to_dict())
        self._output_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    async def get_by_url(self, url: str) -> Classification | None:
        records = await asyncio.to_thread(self._read)
        for item in reversed(records):
            if item.get("url") == url:
                return Classification(
                    url=url,
                    is_illegal=bool(item.get("is_illegal", False)),
                    category=DetectionCategory(str(item.get("category", "clean"))),
                    confidence=float(item.get("confidence", 0)),
                    indicators=[str(value) for value in item.get("indicators", [])],
                    reasoning=str(item.get("reasoning", "")),
                    provider=str(item.get("provider", "unknown")),
                    model=str(item.get("model", "unknown")),
                )
        return None

    def _read(self) -> list[dict[str, object]]:
        if not self._output_path.exists():
            return []
        value = json.loads(self._output_path.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
