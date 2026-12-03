import asyncio
import json
from pathlib import Path

from core.config.app import load_config
from infrastructure.ai.container import build_application


def main() -> None:
    """Run the local sample/pipeline input through the detector."""
    input_path = Path("data/samples.json")
    items = json.loads(input_path.read_text(encoding="utf-8"))
    results = asyncio.run(build_application(load_config()).execute(items))
    print(json.dumps([item.to_dict() if hasattr(item, "to_dict") else item for item in results], indent=2))


if __name__ == "__main__":
    main()
