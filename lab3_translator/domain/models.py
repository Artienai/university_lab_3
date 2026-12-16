from dataclasses import dataclass


@dataclass(frozen=True)
class LanguagePair:
    source: str
    target: str

    def __post_init__(self) -> None:
        if not self.source.strip() or not self.target.strip():
            raise ValueError("Языки не могут быть пустыми")
        if self.source == self.target:
            raise ValueError("Исходный и целевой языки должны различаться")


@dataclass(frozen=True)
class Translation:
    word: str
    translated: str
    source_language: str
    target_language: str
    origin: str = "local"

    def __post_init__(self) -> None:
        if not self.word.strip():
            raise ValueError("Исходное слово не может быть пустым")
        if not self.translated.strip():
            raise ValueError("Перевод не может быть пустым")
        if not self.source_language.strip() or not self.target_language.strip():
            raise ValueError("Не указана языковая пара")
