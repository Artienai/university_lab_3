from dataclasses import replace

from domain.errors import TranslationError
from domain.models import LanguagePair, Translation
from domain.repository import TranslationRepository


class TranslatorService:
    def __init__(self, repository: TranslationRepository, provider) -> None:
        self.repository = repository
        self.provider = provider

    def translate(self, word: str, pair: LanguagePair) -> Translation:
        cleaned_word = word.strip()
        if not cleaned_word:
            raise TranslationError("Введите слово для перевода.")
        if any(character.isspace() for character in cleaned_word):
            raise TranslationError("Введите одно слово, без пробелов.")

        saved = self.repository.find(cleaned_word, pair.source, pair.target)
        if saved is not None:
            return replace(saved, origin="cached" if saved.origin == "online" else saved.origin)

        translated = self.provider.translate(cleaned_word, pair.source, pair.target)
        result = Translation(
            word=cleaned_word,
            translated=translated,
            source_language=pair.source,
            target_language=pair.target,
            origin="online",
        )
        self.repository.add(result)
        return result

    def add_manual(self, word: str, translated: str, pair: LanguagePair) -> Translation:
        try:
            result = Translation(
                word=word.strip(),
                translated=translated.strip(),
                source_language=pair.source,
                target_language=pair.target,
                origin="manual",
            )
        except ValueError as error:
            raise TranslationError(str(error)) from error
        self.repository.add(result)
        return result

    def list_translations(self, pair: LanguagePair) -> list[Translation]:
        return self.repository.list_all(pair.source, pair.target)

    def delete_translation(self, word: str, pair: LanguagePair) -> bool:
        return self.repository.remove(word, pair.source, pair.target)
