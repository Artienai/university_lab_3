# Лабораторная работа № 3. Графический переводчик иностранных слов

Исходный код Python-приложения находится в каталоге `lab3_translator/`. Это не архив: все модули, тесты, данные и прототип интерфейса хранятся в репозитории отдельными файлами.

## Запуск

```bash
cd lab3_translator
python -m pip install -r requirements.txt
python main.py
```

Требуется Python 3.10+ и requests. Tkinter входит в стандартную поставку большинства сборок Python. Для новых переводов нужен интернет.

## Возможности

- выбор исходного и целевого языка;
- перевод одного слова по кнопке или Enter;
- отдельная область результата и таблица локального словаря;
- ручное добавление и удаление записей;
- меню «Файл», «Словарь», «Окно», «Справка»;
- изменение размера окна мышью, пресеты и ручной ввод ширины/высоты;
- кэширование переводов в JSON;
- обработка ошибок ввода, API, сети и файлов;
- выполнение сетевых запросов в отдельном потоке.

## Прототип

Редактируемый макет diagrams.net: [lab3_translator/prototypes/translator_ui.drawio](lab3_translator/prototypes/translator_ui.drawio).

## Структура

Внутри `lab3_translator/`: `application/`, `domain/`, `infrastructure/`, `presentation/gui.py`, `prototypes/`, `tests/`, `data/`, `main.py`, `requirements.txt`.

## Тестирование

```bash
cd lab3_translator
python -m unittest discover -s tests -v
```

Тесты проверяют бизнес-логику, кэширование, добавление и удаление записей, корректные и ошибочные ответы API. HTTP-запросы заменены mock-объектами.

## Технологии

Python, Tkinter, Git/GitHub, requests, JSON, unittest, MyMemory Translation API.
