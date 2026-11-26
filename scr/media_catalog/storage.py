import json
from dataclasses import asdict

from .models import MediaCatalog, MediaItem
from .errors import CorruptedFileError, UnsupportVersionFormat, CatalogError

def save_catalog(catalog: MediaCatalog, path: str) -> None:
    data = {"format_version": 1, "items": [asdict(item) for item in catalog]}

    with open (path, "w", encoding="utf-8") as file:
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
    if version != 1:
        raise UnsupportVersionFormat(f"формат версии {version} не поддерживается")

    items = data.get("items")
    if not isinstance(items, list):
        raise CorruptedFileError("items должен быть списком")

    catalog = MediaCatalog()

    for number, item_data in enumerate(items, start=1):
        if not isinstance(item_data, dict):
            raise CorruptedFileError(f"запись {number} должна быть JSON объектом")

        try:
            catalog.add(MediaItem(**item_data))
        except (CatalogError, TypeError) as error:
            raise CorruptedFileError(error)
        
    return catalog

