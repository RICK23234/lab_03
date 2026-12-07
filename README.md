# Медиатека
Консольный каталог книг, аудио, видео и т.п. Записи можно добавлять, удалять, искать по ID, названию, категории.

## Установка

``` powershell
python3 -m venv venv
venv\bin\activate #Windows venv\Script\activate
pip install -e ".[dev]"
```

## Использование

``` powershell
python -m media_catalog --file a.json add --type "static" --id "img-1" --category "Изображение" --name "Цветы" --creator "Мама" --year 2026 --genre "Природа"

python -m media_catalog --file a.json add --type "readble" --id "book-1" --category "Книга" --name "Война и мир" --creator "Лев Толстой" --year 1869 --genre "Роман" --pages 1984 

python -m media_catalog --file a.json add --type "timed" --id "film-1" --category "Фильм" --name "Мстители" --creator "Джосс Уидон" --year 2012 --genre "Фантистика" --duration 137
```

Для записей есть 3 типа:\
`readble` (книги, учебники и т.п.), для него есть дополнительное поле `--pages`, которое принимает количество страниц\
`static` (фотографии, картинки и т.п.)\
`timed` (фильмы, сериалы и т.п.), для него есть дополнительное поле `--duration`, которые принмает длительность в минутах или в формате ММ:CC/ЧЧ:ММ:CC\

Аргумент `--id` является не обязательным, если не указать его, то программа сама присвоит ID из 8 символов

Первый `add` создает файл каталога, если его еще нет. По умолчанию используется `catalog.json` в корне проекта. Для использования другого файла необходимо указать `--file` перед подкомандой.


Для поиска записей по ID, названию, категории необходимо использовать команды
``` powershell
python -m media_catalog --file a.json get "film-1"
python -m media_catalog --file a.json get-by-name "Мстители"
python -m media_catalog --file a.json get-by-category "Фантастика"
```
Поиски по имени и категории не чуствительны к регистру


Для просмотра всех записей необходимо использовать команду
``` powershell
python -m media_catalog --file a.json list
```

Для удаления записи по ID необходимо использовать команду
``` powershell
python -m media_catalog --file a.json remove "film-1"
```

## Структура
```
lab_03/
├── scr/
│    └── media_catalog/
│        ├── __init__.py
│        ├── __main__.py
│        ├── errors.py
│        ├── models.py
│        └── storage.py
│
├── tests/
│    ├── data/
│    ├── test_catalog.py
│    ├── test_cli.py
│    └── test_storage.py
├── catalog.json
├── pyproject.toml
└── README.md
```

## Тесты и линтер
``` powershell
python -m pytest
ruff check .
```
