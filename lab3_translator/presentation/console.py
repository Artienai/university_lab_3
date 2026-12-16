from application.translator_service import TranslatorService
from domain.errors import TranslationError
from domain.models import LanguagePair

LANGUAGE_PAIRS = {
    "1": ("en", "ru", "Английский → Русский"),
    "2": ("ru", "en", "Русский → Английский"),
    "3": ("de", "ru", "Немецкий → Русский"),
    "4": ("fr", "ru", "Французский → Русский"),
    "5": ("es", "ru", "Испанский → Русский"),
    "6": ("it", "ru", "Итальянский → Русский"),
    "7": ("ru", "de", "Русский → Немецкий"),
    "8": ("ru", "fr", "Русский → Французский"),
    "9": ("ru", "es", "Русский → Испанский"),
    "10": ("ru", "it", "Русский → Итальянский"),
}


class Console:
    def __init__(self, service: TranslatorService) -> None:
        self.service = service
        self.pair = LanguagePair("en", "ru")

    def _choose_pair(self) -> None:
        print("\nВыберите направление перевода:")
        for key, (_, _, label) in LANGUAGE_PAIRS.items():
            print(f"{key}. {label}")
        choice = input("Ваш выбор: ").strip()
        selected = LANGUAGE_PAIRS.get(choice)
        if selected is None:
            print("Неизвестный вариант. Направление не изменено.")
            return
        self.pair = LanguagePair(selected[0], selected[1])
        print(f"Текущее направление: {selected[2]}")

    def _translate(self) -> None:
        word = input("Введите одно слово: ").strip()
        try:
            result = self.service.translate(word, self.pair)
            print(f"{result.word} → {result.translated}")
            if result.origin == "online":
                print("Перевод получен из сети и сохранён в локальном словаре.")
            elif result.origin == "cached":
                print("Перевод найден в локальном кэше.")
            else:
                print("Перевод найден в локальном словаре.")
        except TranslationError as error:
            print(f"Ошибка: {error}")

    def _add_translation(self) -> None:
        word = input("Иностранное слово: ").strip()
        translated = input("Его перевод: ").strip()
        try:
            self.service.add_manual(word, translated, self.pair)
            print("Запись сохранена.")
        except TranslationError as error:
            print(f"Ошибка: {error}")

    def _show_dictionary(self) -> None:
        try:
            entries = self.service.list_translations(self.pair)
            if not entries:
                print("В локальном словаре пока нет записей для этой языковой пары.")
                return
            print("\nЛокальный словарь:")
            for entry in sorted(entries, key=lambda item: item.word.casefold()):
                print(f"{entry.word} — {entry.translated}")
        except TranslationError as error:
            print(f"Ошибка чтения словаря: {error}")

    def _delete_translation(self) -> None:
        word = input("Какое слово удалить? ").strip()
        try:
            if self.service.delete_translation(word, self.pair):
                print("Запись удалена.")
            else:
                print("Такой записи нет.")
        except TranslationError as error:
            print(f"Ошибка удаления записи: {error}")

    def run(self) -> None:
        print("=== Переводчик иностранных слов ===")
        while True:
            print(f"\nНаправление: {self.pair.source} → {self.pair.target}")
            print("1. Перевести слово")
            print("2. Добавить перевод вручную")
            print("3. Показать локальный словарь")
            print("4. Удалить запись из словаря")
            print("5. Изменить направление перевода")
            print("0. Выход")
            choice = input("Выберите действие: ").strip()
            if choice == "1":
                self._translate()
            elif choice == "2":
                self._add_translation()
            elif choice == "3":
                self._show_dictionary()
            elif choice == "4":
                self._delete_translation()
            elif choice == "5":
                self._choose_pair()
            elif choice == "0":
                print("Работа программы завершена.")
                break
            else:
                print("Неизвестная команда. Выберите пункт меню от 0 до 5.")
