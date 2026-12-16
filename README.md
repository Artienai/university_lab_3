# Лабораторная работа № 3. Графический переводчик иностранных слов

Python-приложение с графическим интерфейсом Tkinter для перевода отдельных слов через MyMemory Translation API. Есть локальный словарь JSON, прототип окна в diagrams.net, меню, настройка размеров и обработка ошибок.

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
- отображение результата в отдельной области;
- таблица локального словаря, ручное добавление и удаление;
- меню «Файл», «Словарь», «Окно», «Справка»;
- изменение размера окна мышью, выбор пресетов и ручной ввод ширины/высоты;
- кэширование переводов в JSON;
- обработка ошибок ввода, API, сети и файлов;
- выполнение сетевых запросов в отдельном потоке.

## Структура

```text
lab3_translator/
  application/       бизнес-логика
  data/              локальный словарь JSON
  domain/            модели и исключения
  infrastructure/    API и JSON-хранилище
  presentation/gui.py интерфейс Tkinter
  prototypes/        редактируемый макет draw.io
  tests/             модульные тесты
  main.py
  requirements.txt
```

## Прототип

Редактируемый макет: [prototypes/translator_ui.drawio](lab3_translator/prototypes/translator_ui.drawio). Открывается в diagrams.net.

## Тестирование

```bash
python -m unittest discover -s tests -v
```

Проверяются бизнес-логика, кэширование, добавление и удаление записей, корректные и ошибочные ответы API. HTTP-запросы в тестах заменены mock-объектами.

## Технологии

Python, Tkinter, Git/GitHub, requests, JSON, unittest, MyMemory Translation API.
