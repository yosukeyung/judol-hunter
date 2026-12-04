import asyncio
import json
from pathlib import Path

from core.config.app import AppConfig
from core.config.bootstrap import bootstrap


def main() -> None:
    """Run the local sample/pipeline input through the detector."""
    config = bootstrap()
    asyncio.run(run(config))


async def run(config: AppConfig) -> None:
    input_path = Path("mocks/samples.json")
    items = json.loads(input_path.read_text(encoding="utf-8"))

    # analyze = WebsiteAnalysisService(
    #     HTTPCrawler(config.ai.timeout_s, config.ai.max_content_length),
    #     HTMLPreprocessor(config.ai.max_content_length),
    #     KeywordFilterService(),
    #     build_classifier(config.ai),
    # )
    # service = BatchAnalysisService(analyze, config.ai.max_concurrent_analyses)

    # try:
    #     await service.execute(items)
    # finally:
    #     await service.close()


if __name__ == "__main__":
    main()
