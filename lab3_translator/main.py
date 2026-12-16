"""Точка входа графического приложения-переводчика."""
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from application.translator_service import TranslatorService
from infrastructure.json_translation_repository import JsonTranslationRepository
from infrastructure.mymemory_client import MyMemoryClient
from presentation.gui import TranslatorApp


def main():
    base = Path(__file__).resolve().parent
    repository = JsonTranslationRepository(base / "data" / "translations.json")
    service = TranslatorService(repository, MyMemoryClient(timeout=8.0))
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise SystemExit(f"Не удалось запустить Tkinter: {error}") from error

    def callback_error(error_type, error, traceback):
        messagebox.showerror(
            "Внутренняя ошибка",
            f"Возникла ошибка. Приложение продолжит работу.\n\n{error}",
            parent=root,
        )

    root.report_callback_exception = callback_error
    TranslatorApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
