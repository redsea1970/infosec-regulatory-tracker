# InfoSec Regulatory Tracker

Учебный инструмент для локального ведения реестра нормативных документов по информационной безопасности, их редакций и связанных требований.

Проект предназначен для демонстрации навыков разработки прикладных инструментов учёта и анализа нормативной документации. Он не является официальной системой правового мониторинга и не заменяет проверку актуальности документов по первоисточникам.

## Возможности

* регистрация нормативных документов с указанием названия, издателя, типа и регистрационного номера;
* хранение редакций документов, дат публикации и вступления в силу, ссылок на источники и примечаний;
* ведение требований с кодами и тематическими категориями;
* изменение статуса документа: `draft`, `active`, `archived`;
* вычисление SHA-256 для локальных файлов;
* программное сравнение наборов требований между редакциями;
* экспорт реестра в JSON и Markdown;
* хранение данных в локальной базе SQLite.

## Технологический стек

* Python 3.13+
* SQLite
* argparse
* dataclasses
* hashlib
* pytest и pytest-cov
* Ruff
* mypy

## Архитектура

```mermaid
flowchart TD
    CLI\[CLI: argparse] --> Service\[RegulatoryService]
    Service --> Repository\[RegulatoryRepository]
    Repository --> DB\[(SQLite)]
    Service --> Models\[Data models]
    Service --> Hash\[SHA-256]
    CLI --> Export\[JSON / Markdown export]
    Compare\[Revision comparison] --> Models
```

## Структура проекта

```text
infosec-regulatory-tracker/
├── src/
│   └── regulatory\_tracker/
│       ├── \_\_init\_\_.py
│       ├── cli.py
│       ├── comparison.py
│       ├── database.py
│       ├── export.py
│       ├── models.py
│       ├── repository.py
│       └── service.py
├── tests/
│   └── test\_registry.py
├── data/
├── reports/
├── pyproject.toml
└── README.md
```

## Установка

Требуется Python 3.13 или новее.

```powershell
py -3.13 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".\[dev]"
```

## Использование

Инициализация базы данных:

```powershell
regulatory-tracker --db data\\registry.db init
```

Добавление документа:

```powershell
regulatory-tracker --db data\\registry.db add-document --title "Название нормативного документа" --issuer "Издатель" --type "Приказ" --number "123"
```

Просмотр списка документов:

```powershell
regulatory-tracker --db data\\registry.db list
```

Просмотр документа и связанных с ним данных:

```powershell
regulatory-tracker --db data\\registry.db show 1
```

Добавление редакции:

```powershell
regulatory-tracker --db data\\registry.db add-revision 1 --designation "Редакция 1" --published "2026-01-01" --effective "2026-02-01" --source "https://example.org/document" --notes "Пример примечания"
```

Добавление требования:

```powershell
regulatory-tracker --db data\\registry.db add-requirement 1 --code "REQ-001" --text "Описание требования" --topic "Организационные меры"
```

Изменение статуса документа:

```powershell
regulatory-tracker --db data\\registry.db set-status 1 active
```

Вычисление SHA-256 файла:

```powershell
regulatory-tracker hash .\\path\\to\\file.pdf
```

Экспорт реестра:

```powershell
regulatory-tracker --db data\\registry.db export --format json --output reports\\registry.json
regulatory-tracker --db data\\registry.db export --format markdown --output reports\\registry.md
```

Справка CLI:

```powershell
regulatory-tracker --help
regulatory-tracker add-revision --help
```

## Сравнение редакций

Модуль `comparison.py` содержит программную логику сопоставления требований двух редакций. Результат сравнения группирует требования на добавленные, удалённые, изменённые и неизменившиеся. В текущей версии эта возможность реализована как модуль Python, отдельной команды `compare` в CLI нет.

## Проверки качества

Запуск тестов:

```powershell
pytest -q
```

Проверка стиля:

```powershell
ruff check .
```

Статическая проверка типов:

```powershell
mypy src tests
```

## Ограничения

* данные хранятся локально в SQLite;
* автоматическое получение нормативных документов из внешних источников не реализовано;
* актуальность, юридическая сила и применимость документов требуют самостоятельной проверки по официальным источникам;
* проект является учебной реализацией и не предназначен для использования в качестве сертифицированной системы нормативного контроля.

## Назначение

Проект демонстрирует разработку инструмента для структурированного учёта нормативных документов в области информационной безопасности, ведения редакций и требований, контроля целостности файлов и подготовки машиночитаемых и текстовых выгрузок.

Учебная реализация разработана с использованием Python и помощи OpenAI.



\## Демонстрационные материалы



В каталоге `reports/` находятся примеры результатов работы:



\- `demo.json` — пример экспорта реестра в JSON;

\- `demo.md` — пример экспорта реестра в Markdown.



Каталог `data/` содержит локальные базы SQLite, используемые при демонстрации и тестировании проекта.



\## Результаты проверок



Последний подтверждённый запуск проверок:



| Проверка | Результат |

|---|---|

| Ruff | All checks passed |

| mypy | Success: no issues found in 9 source files |

| pytest | 15 passed |



Результаты относятся к текущей проверенной версии проекта и могут изменяться при дальнейшей разработке.



\## Обратная связь



Если вы обнаружили ошибку или неточность, сообщите об этом автору проекта, указав шаги для воспроизведения проблемы и ожидаемое поведение.



Проект является учебной работой. Обнаруженные замечания могут использоваться для дальнейшего улучшения реализации.
