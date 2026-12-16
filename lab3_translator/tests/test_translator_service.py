import tempfile
import unittest
from pathlib import Path

from application.translator_service import TranslatorService
from domain.errors import TranslationError
from domain.models import LanguagePair
from infrastructure.json_translation_repository import JsonTranslationRepository


class FakeProvider:
    def __init__(self, result="перевод"):
        self.result = result
        self.calls = 0

    def translate(self, word, source_language, target_language):
        self.calls += 1
        return self.result


class TranslatorServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        repository = JsonTranslationRepository(Path(self.temp_dir.name) / "translations.json")
        self.provider = FakeProvider("мир")
        self.service = TranslatorService(repository, self.provider)
        self.pair = LanguagePair("en", "ru")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_online_translation_is_saved(self):
        result = self.service.translate("world", self.pair)
        self.assertEqual(result.translated, "мир")
        self.assertEqual(result.origin, "online")
        self.assertEqual(len(self.service.list_translations(self.pair)), 1)

    def test_second_translation_uses_cache(self):
        self.service.translate("world", self.pair)
        cached = self.service.translate("WORLD", self.pair)
        self.assertEqual(self.provider.calls, 1)
        self.assertEqual(cached.origin, "cached")

    def test_empty_word_is_rejected(self):
        with self.assertRaises(TranslationError):
            self.service.translate("   ", self.pair)

    def test_sentence_is_rejected(self):
        with self.assertRaises(TranslationError):
            self.service.translate("hello world", self.pair)

    def test_manual_entry_is_saved(self):
        result = self.service.add_manual("apple", "яблоко", self.pair)
        self.assertEqual(result.origin, "manual")
        self.assertEqual(self.service.translate("apple", self.pair).translated, "яблоко")
        self.assertEqual(self.provider.calls, 0)

    def test_delete_entry(self):
        self.service.add_manual("apple", "яблоко", self.pair)
        self.assertTrue(self.service.delete_translation("apple", self.pair))
        self.assertFalse(self.service.delete_translation("apple", self.pair))

    def test_different_language_pairs_are_separate(self):
        self.service.add_manual("gift", "подарок", LanguagePair("en", "ru"))
        self.assertEqual(self.service.list_translations(LanguagePair("de", "ru")), [])


if __name__ == "__main__":
    unittest.main()
