from pathlib import Path

from application.translator_service import TranslatorService
from infrastructure.json_translation_repository import JsonTranslationRepository
from infrastructure.mymemory_client import MyMemoryClient
from presentation.console import Console


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    repository = JsonTranslationRepository(project_dir / "data" / "translations.json")
    provider = MyMemoryClient(timeout=8.0)
    service = TranslatorService(repository, provider)
    Console(service).run()


if __name__ == "__main__":
    main()
