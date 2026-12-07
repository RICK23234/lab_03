from pathlib import Path
from tempfile import TemporaryDirectory

from scr.media_catalog.__main__ import main
from scr.media_catalog.storage import load_catalog


def add_args(path, item_type):
    return [
        "--file", str(path),
        "add",
        "--type", item_type,
        "--name", "Запись",
        "--year", "2021",
        "--category", "тест",
        "--creator", "Автор",
        "--genre", "жанр",
    ]


def test_static_rejects_pages():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "static") + ["--pages", "50"]

        assert main(args) == 2
        assert not path.exists()


def test_static_rejects_duration():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "static") + ["--duration", "2:23"]

        assert main(args) == 2
        assert not path.exists()


def test_readable_rejects_duration():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "readble") + [
            "--pages", "50", "--duration", "2:23"
        ]

        assert main(args) == 2
        assert not path.exists()


def test_timed_rejects_pages():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "timed") + [
            "--duration", "2:23", "--pages", "50"
        ]

        assert main(args) == 2
        assert not path.exists()


def test_add_uses_the_supplied_id():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "readble") + ["--id", "book-1", "--pages", "50"]

        assert main(args) == 0
        assert load_catalog(path).get("book-1").pages == "50"


def test_add_generates_an_id():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "catalog.json"
        args = add_args(path, "timed") + ["--duration", "2:23"]

        assert main(args) == 0
        item = next(iter(load_catalog(path)))
        assert len(item.id) == 8
        assert item.duration == "2:23"
