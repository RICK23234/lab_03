from dataclasses import replace

import pytest

from scr.media_catalog.errors import (
    CategoryFoundError,
    DuplicateIDError,
    IDFoundError,
    InvalidMediaTypeError,
    NameFoundError,
)
from scr.media_catalog.models import MediaCatalog, MediaItem


def make_book():
    return MediaItem("book-1", "Дюна", 1965, "книга", "Фрэнк Герберт", "фантастика")


def test_book_has_no_duration():
    book = make_book()
    assert book.duration is None


def test_invalid_media_item():
    book = make_book()
    cases = [
        {"id": ""},
        {"name": " "},
        {"year": True},
        {"category": ""},
        {"creator": ""},
        {"genre": ""},
        {"duration": 120},
        {"category": "фильм"},
        {"category": "фильм", "duration": 0},
        {"category": "фильм", "duration": True},
    ]
    for changes in cases:
        with pytest.raises(InvalidMediaTypeError):
            replace(book, **changes)


def test_add_get_remove():
    book = make_book()
    catalog = MediaCatalog()
    catalog.add(book)
    assert catalog.get(book.id) is book
    assert book.id in catalog

    catalog.remove(book.id)
    assert book.id not in catalog
    assert len(catalog) == 0

    with pytest.raises(IDFoundError):
        catalog.get(book.id)
    with pytest.raises(IDFoundError):
        catalog.remove(book.id)


def test_duplicate_id():
    book = make_book()
    catalog = MediaCatalog()
    catalog.add(book)

    with pytest.raises(DuplicateIDError):
        catalog.add(replace(book, name="Другая книга"))

    assert catalog.get(book.id) is book
    assert len(catalog) == 1


def make_catalog():
    book = make_book()
    film = replace(book, id="film-1", category="фильм", duration=155)
    catalog = MediaCatalog()
    catalog.add(film)
    catalog.add(book)
    return catalog


def test_catalog_length():
    assert len(make_catalog()) == 2


def test_iteration_order():
    catalog = make_catalog()
    expected = ["film-1", "book-1"]
    assert [item.id for item in catalog] == expected
    assert [item.id for item in catalog] == expected


def test_find_by_name():
    result = make_catalog().find_by_name("ДЮНА")
    assert [item.id for item in result] == ["film-1", "book-1"]


def test_find_by_category():
    assert make_catalog().find_by_category("КНИГА") == [make_book()]


def test_category_results_are_independent():
    catalog = make_catalog()
    result = catalog.find_by_category("книга")
    result.clear()
    assert catalog.find_by_category("книга") == [make_book()]


def test_search_missing_name():
    catalog = make_catalog()
    with pytest.raises(NameFoundError):
        catalog.find_by_name("Неизвестное название")


def test_search_missing_category():
    catalog = make_catalog()
    with pytest.raises(CategoryFoundError):
        catalog.find_by_category("аудиокнига")
