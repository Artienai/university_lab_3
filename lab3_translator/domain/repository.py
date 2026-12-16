from typing import Protocol

from domain.models import Translation


class TranslationRepository(Protocol):
    def find(self, word: str, source_language: str, target_language: str) -> Translation | None:
        ...

    def add(self, translation: Translation) -> None:
        ...

    def remove(self, word: str, source_language: str, target_language: str) -> bool:
        ...

    def list_all(self, source_language: str, target_language: str) -> list[Translation]:
        ...
