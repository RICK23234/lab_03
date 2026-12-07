from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from scr.media_catalog.errors import CorruptedFileError, UnsupportVersionFormat
from scr.media_catalog.models import MediaItem, ReadableItem, TimeBasedItem
from scr.media_catalog.storage import load_catalog, save_catalog

DATA = Path(__file__).parent / "data"
VALID = DATA / "valid.json"


def test_load_restores_item_classes():
    catalog = load_catalog(VALID)

    assert type(catalog.get("photo-1")) is MediaItem
    assert isinstance(catalog.get("book-1"), ReadableItem)
    assert isinstance(catalog.get("film-1"), TimeBasedItem)


def test_save_and_load():
    catalog = load_catalog(VALID)

    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        save_catalog(catalog, path)

        assert list(load_catalog(path)) == list(catalog)


def test_corrupted_json_raises():
    with pytest.raises(CorruptedFileError):
        load_catalog(DATA / "corrupted.json")


def test_invalid_json_root_raises():
    with pytest.raises(CorruptedFileError):
        load_catalog(DATA / "invalid_root.json")


def test_unknown_format_version_raises():
    with pytest.raises(UnsupportVersionFormat):
        load_catalog(DATA / "unknown_version.json")


def test_loading_corrupted_record_raises():
    catalog = load_catalog(VALID)
    original = list(catalog)

    with pytest.raises(CorruptedFileError):
        catalog = load_catalog(DATA / "partially_corrupted.json")

    assert list(catalog) == original
    assert "book-2" not in catalog
