"""Графический интерфейс переводчика на Tkinter."""
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from domain.errors import TranslationError
from domain.models import LanguagePair

LANGUAGES = {"Русский": "ru", "Английский": "en", "Немецкий": "de",
             "Французский": "fr", "Испанский": "es", "Итальянский": "it"}
ORIGINS = {"online": "API", "cached": "Кэш", "manual": "Вручную", "local": "Словарь"}


class TranslatorApp:
    def __init__(self, root, service):
        self.root, self.service = root, service
        self.busy = False
        root.title("Переводчик иностранных слов")
        root.geometry("1000x760")
        root.minsize(720, 560)
        root.resizable(True, True)
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        self._menu()
        self._layout()
        self.refresh()

    def _menu(self):
        bar = tk.Menu(self.root)
        file_menu = tk.Menu(bar, tearoff=False)
        file_menu.add_command(label="Выход", command=self.root.destroy, accelerator="Ctrl+Q")
        bar.add_cascade(label="Файл", menu=file_menu)
        dict_menu = tk.Menu(bar, tearoff=False)
        dict_menu.add_command(label="Обновить", command=self.refresh)
        dict_menu.add_command(label="Добавить перевод", command=self.add_manual)
        dict_menu.add_command(label="Удалить выбранное", command=self.delete_selected)
        bar.add_cascade(label="Словарь", menu=dict_menu)
        win_menu = tk.Menu(bar, tearoff=False)
        for label, w, h in [("Компактный 800×600", 800, 600),
                            ("Стандартный 1000×760", 1000, 760),
                            ("Большой 1280×900", 1280, 900)]:
            win_menu.add_command(label=label, command=lambda x=w, y=h: self.root.geometry(f"{x}x{y}"))
        win_menu.add_command(label="Размер вручную…", command=self.custom_size)
        bar.add_cascade(label="Окно", menu=win_menu)
        help_menu = tk.Menu(bar, tearoff=False)
        help_menu.add_command(label="О программе", command=lambda: messagebox.showinfo(
            "О программе", "Переводчик иностранных слов\nPython · Tkinter · MyMemory API"))
        bar.add_cascade(label="Справка", menu=help_menu)
        self.root.config(menu=bar)
        self.root.bind("<Control-q>", lambda _e: self.root.destroy())
        self.root.bind("<Return>", lambda _e: self.translate())

    def _layout(self):
        frame = ttk.Frame(self.root, padding=18)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(3, weight=1)
        frame.rowconfigure(4, weight=2)
        ttk.Label(frame, text="Переводчик иностранных слов",
                  font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(frame, text="Перевод слов и локальный словарь").grid(
            row=1, column=0, sticky="w", pady=(2, 14))
        panel = ttk.LabelFrame(frame, text="Перевод", padding=12)
        panel.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(2, weight=1)
        self.source = tk.StringVar(value="Английский")
        self.target = tk.StringVar(value="Русский")
        ttk.Label(panel, text="Исходный язык").grid(row=0, column=0, sticky="w")
        ttk.Label(panel, text="Язык перевода").grid(row=0, column=2, sticky="w")
        ttk.Combobox(panel, textvariable=self.source, values=list(LANGUAGES),
                     state="readonly").grid(row=1, column=0, sticky="ew", pady=5)
        ttk.Button(panel, text="⇄", command=self.swap).grid(row=1, column=1, padx=10)
        ttk.Combobox(panel, textvariable=self.target, values=list(LANGUAGES),
                     state="readonly").grid(row=1, column=2, sticky="ew", pady=5)
        ttk.Label(panel, text="Введите одно слово").grid(row=2, column=0, columnspan=3, sticky="w")
        row = ttk.Frame(panel)
        row.grid(row=3, column=0, columnspan=3, sticky="ew")
        row.columnconfigure(0, weight=1)
        self.word = tk.StringVar()
        self.entry = ttk.Entry(row, textvariable=self.word, font=("Segoe UI", 12))
        self.entry.grid(row=0, column=0, sticky="ew", ipady=6)
        self.button = ttk.Button(row, text="Перевести", command=self.translate)
        self.button.grid(row=0, column=1, padx=(8, 0))
        result = ttk.LabelFrame(frame, text="Результат", padding=12)
        result.grid(row=3, column=0, sticky="nsew", pady=(0, 12))
        result.columnconfigure(0, weight=1)
        result.rowconfigure(0, weight=1)
        self.output = tk.StringVar(value="Здесь появится перевод.")
        ttk.Label(result, textvariable=self.output, anchor="nw", justify="left",
                  wraplength=900, font=("Segoe UI", 14), padding=12).grid(
                      row=0, column=0, sticky="nsew")
        self.status = tk.StringVar(value="Готово")
        ttk.Label(result, textvariable=self.status).grid(row=1, column=0, sticky="w")
        book = ttk.LabelFrame(frame, text="Локальный словарь", padding=10)
        book.grid(row=4, column=0, sticky="nsew")
        book.columnconfigure(0, weight=1)
        book.rowconfigure(0, weight=1)
        self.table = ttk.Treeview(book, columns=("word", "translation", "origin"),
                                  show="headings")
        for col, title, width in [("word", "Слово", 180),
                                  ("translation", "Перевод", 260),
                                  ("origin", "Источник", 120)]:
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w")
        self.table.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(book, orient="vertical", command=self.table.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scroll.set)
        actions = ttk.Frame(book)
        actions.grid(row=1, column=0, columnspan=2, sticky="w", pady=8)
        ttk.Button(actions, text="Обновить", command=self.refresh).pack(side="left")
        ttk.Button(actions, text="Добавить вручную", command=self.add_manual).pack(side="left", padx=6)
        ttk.Button(actions, text="Удалить выбранное", command=self.delete_selected).pack(side="left")

    def pair(self):
        a, b = LANGUAGES[self.source.get()], LANGUAGES[self.target.get()]
        if a == b:
            raise TranslationError("Выберите разные языки.")
        return LanguagePair(a, b)

    def translate(self):
        if self.busy:
            return
        word = self.word.get().strip()
        if not word:
            messagebox.showwarning("Ввод", "Введите слово.", parent=self.root)
            return
        try:
            pair = self.pair()
        except TranslationError as exc:
            messagebox.showwarning("Языки", str(exc), parent=self.root)
            return
        self.busy = True
        self.button.config(state="disabled")
        self.status.set("Перевод выполняется…")

        def worker():
            try:
                result = self.service.translate(word, pair)
                self.root.after(0, lambda: self.done(result))
            except Exception as exc:
                self.root.after(0, lambda error=exc: self.failed(error))
        threading.Thread(target=worker, daemon=True).start()

    def done(self, result):
        self.busy = False
        self.button.config(state="normal")
        self.output.set(f"{result.word}  →  {result.translated}")
        self.status.set("Источник: " + ORIGINS.get(result.origin, result.origin))
        self.refresh()

    def failed(self, error):
        self.busy = False
        self.button.config(state="normal")
        self.status.set("Перевод не выполнен")
        messagebox.showerror("Ошибка перевода", str(error), parent=self.root)

    def refresh(self):
        if not hasattr(self, "table"):
            return
        try:
            items = self.service.list_translations(self.pair())
            self.table.delete(*self.table.get_children())
            for item in sorted(items, key=lambda x: x.word.casefold()):
                self.table.insert("", "end", values=(
                    item.word, item.translated, ORIGINS.get(item.origin, item.origin)))
            self.status.set(f"Записей в словаре: {len(items)}")
        except Exception as exc:
            self.status.set(f"Ошибка чтения словаря: {exc}")

    def add_manual(self):
        try:
            pair = self.pair()
            word = simpledialog.askstring("Новая запись", "Исходное слово:", parent=self.root)
            if word is None:
                return
            translation = simpledialog.askstring("Новая запись", "Перевод:", parent=self.root)
            if translation is None:
                return
            self.service.add_manual(word, translation, pair)
            self.refresh()
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc), parent=self.root)

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Словарь", "Выберите запись в таблице.", parent=self.root)
            return
        word = self.table.item(selected[0], "values")[0]
        if messagebox.askyesno("Удаление", f"Удалить «{word}»?", parent=self.root):
            try:
                self.service.delete_translation(word, self.pair())
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка словаря", str(exc), parent=self.root)

    def swap(self):
        a, b = self.source.get(), self.target.get()
        self.source.set(b)
        self.target.set(a)
        self.refresh()

    def custom_size(self):
        width = simpledialog.askinteger("Размер окна", "Ширина (720–2200):",
                                        minvalue=720, maxvalue=2200, parent=self.root)
        if width is None:
            return
        height = simpledialog.askinteger("Размер окна", "Высота (560–1600):",
                                         minvalue=560, maxvalue=1600, parent=self.root)
        if height is not None:
            self.root.geometry(f"{width}x{height}")
