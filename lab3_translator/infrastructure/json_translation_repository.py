import json
from pathlib import Path

from domain.errors import RepositoryError
from domain.models import Translation


class JsonTranslationRepository:
    """Хранит пользовательский словарь и кэш переводов в JSON."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self._write([])

    def _read(self) -> list[dict]:
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise RepositoryError("Формат файла словаря должен содержать список записей.")
            return data
        except json.JSONDecodeError as error:
            raise RepositoryError("Файл словаря содержит некорректный JSON.") from error
        except OSError as error:
            raise RepositoryError(f"Не удалось прочитать словарь: {error}") from error

    def _write(self, records: list[dict]) -> None:
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
            with temporary_path.open("w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False, indent=4)
            temporary_path.replace(self.file_path)
        except OSError as error:
            raise RepositoryError(f"Не удалось сохранить словарь: {error}") from error

    @staticmethod
    def _from_record(record: dict) -> Translation:
        try:
            return Translation(
                word=record["word"],
                translated=record["translated"],
                source_language=record["source_language"],
                target_language=record["target_language"],
                origin=record.get("origin", "local"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise RepositoryError("В словаре найдена запись с неверной структурой.") from error

    @staticmethod
    def _to_record(translation: Translation) -> dict:
        return {
            "word": translation.word,
            "translated": translation.translated,
            "source_language": translation.source_language,
            "target_language": translation.target_language,
            "origin": translation.origin,
        }

    def find(self, word: str, source_language: str, target_language: str) -> Translation | None:
        normalized = word.strip().casefold()
        for record in self._read():
            item = self._from_record(record)
            if (
                item.word.casefold() == normalized
                and item.source_language == source_language
                and item.target_language == target_language
            ):
                return item
        return None

    def add(self, translation: Translation) -> None:
        records = self._read()
        normalized = translation.word.strip().casefold()
        for index, record in enumerate(records):
            item = self._from_record(record)
            if (
                item.word.casefold() == normalized
                and item.source_language == translation.source_language
                and item.target_language == translation.target_language
            ):
                records[index] = self._to_record(translation)
                self._write(records)
                return
        records.append(self._to_record(translation))
        self._write(records)

    def remove(self, word: str, source_language: str, target_language: str) -> bool:
        records = self._read()
        normalized = word.strip().casefold()
        filtered = [
            record for record in records
            if not (
                self._from_record(record).word.casefold() == normalized
                and record["source_language"] == source_language
                and record["target_language"] == target_language
            )
        ]
        if len(filtered) == len(records):
            return False
        self._write(filtered)
        return True

    def list_all(self, source_language: str, target_language: str) -> list[Translation]:
        return [
            item for item in (self._from_record(record) for record in self._read())
            if item.source_language == source_language and item.target_language == target_language
        ]
