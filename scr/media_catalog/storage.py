import json
from dataclasses import asdict, fields

from .errors import CatalogError, CorruptedFileError, UnsupportVersionFormat
from .models import MediaCatalog, MediaItem, ReadableItem, TimeBasedItem


def build_schema() -> dict[str, list[str]]:
    return {
        model.__name__: sorted(field.name for field in fields(model))
        for model in (MediaItem, ReadableItem, TimeBasedItem)
    }


def save_catalog(catalog: MediaCatalog, path: str) -> None:
    schema = build_schema()
    version = 1

    try:
        with open(path, "r", encoding="utf-8") as file:
            previous = json.load(file)
    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise CorruptedFileError("не удалось прочитать файл")
    else:
        if not isinstance(previous, dict):
            raise CorruptedFileError("файл быть JSON объектом")
        version = previous.get("format_version")

        if previous.get("schema") != schema:
            version += 1

    data = {
        "format_version": version,
        "schema": schema,
        "items": [asdict(item) for item in catalog],
    }

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_catalog(path: str) -> MediaCatalog:
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise CorruptedFileError("не удалось прочитать файл")

    if not isinstance(data, dict):
        raise CorruptedFileError("файл должен быть JSON")

    version = data.get("format_version")
    if type(version) is not int:
        raise CorruptedFileError("format_version должен быть числом")
    if data.get("schema") != build_schema():
        raise UnsupportVersionFormat(
            f"формат версии {version} не поддерживается"
        )

    items = data.get("items")
    if not isinstance(items, list):
        raise CorruptedFileError("items должен быть списком")

    catalog = MediaCatalog()

    for number, item_data in enumerate(items, start=1):
        if not isinstance(item_data, dict):
            raise CorruptedFileError(
                f"запись {number} должна быть JSON объектом"
            )

        if "pages" in item_data:
            item_class = ReadableItem
        elif "duration" in item_data:
            item_class = TimeBasedItem
        else:
            item_class = MediaItem

        try:
            catalog.add(item_class(**item_data))
        except (CatalogError, TypeError) as error:
            raise CorruptedFileError(error)

    return catalog
