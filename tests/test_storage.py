import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from scr.media_catalog.errors import CorruptedFileError, UnsupportVersionFormat
from scr.media_catalog.storage import load_catalog, save_catalog

DATA = Path(__file__).parent / "data"
VALID = DATA / "valid.json"
CORRUPTED = DATA / "corrupted.json"
INVALID_ROOT = DATA / "invalid_root.json"
UNKNOWN_VERSION = DATA / "unknown_version.json"
PARTIALLY_CORRUPTED = DATA / "partially_corrupted.json"


def test_load_count():
    assert len(load_catalog(VALID)) == 2


def test_load_order():
    assert [item.id for item in load_catalog(VALID)] == ["book-1", "film-1"]


def test_json_round_trip():
    original = load_catalog(VALID)
    with TemporaryDirectory() as directory:
        path = Path(directory) / "saved.json"
        save_catalog(original, path)
        assert list(load_catalog(path)) == list(original)
        assert json.loads(path.read_text(encoding="utf-8"))["format_version"] == 1


def test_corrupted_json():
    with pytest.raises(CorruptedFileError):
        load_catalog(CORRUPTED)


def test_invalid_json_root():
    with pytest.raises(CorruptedFileError):
        load_catalog(INVALID_ROOT)


def test_unknown_version():
    with pytest.raises(UnsupportVersionFormat, match="99"):
        load_catalog(UNKNOWN_VERSION)


def test_failed_load_preserves_existing_catalog():
    catalog = load_catalog(VALID)
    original_items = list(catalog)

    with pytest.raises(CorruptedFileError):
        catalog = load_catalog(PARTIALLY_CORRUPTED)

    assert list(catalog) == original_items
