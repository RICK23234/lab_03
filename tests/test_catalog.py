import pytest

from scr.media_catalog.errors import (
    CategoryFoundError,
    DuplicateIDError,
    IDFoundError,
    InvalidMediaTypeError,
    NameFoundError,
)
from scr.media_catalog.models import MediaCatalog, ReadableItem, TimeBasedItem


def make_book(year="1965", pages="240"):
    return ReadableItem(
        "book-1", "Дюна", year, "книга", "Фрэнк Герберт", "фантастика", pages
    )


def make_film(duration="2:35:00"):
    return TimeBasedItem(
        "film-1",
        "Дюна",
        "2021",
        "фильм",
        "Дени Вильнёв",
        "фантастика",
        duration,
    )


def test_book_fields():
    book = make_book()
    assert book.year == "1965"
    assert book.pages == "240"


def test_invalid_year_raises():
    with pytest.raises(InvalidMediaTypeError, match="год"):
        make_book(year="1965.5")


def test_zero_pages_raises():
    with pytest.raises(InvalidMediaTypeError, match="страниц"):
        make_book(pages="0")


def test_duration_entered_in_minutes():
    assert make_film(duration="50").duration == "50:00"


def test_duration_under_a_minute():
    assert make_film(duration="0:05").duration == "0:05"


def test_duration_over_a_day():
    assert make_film(duration="25:00:00").duration == "25:00:00"


def test_invalid_minutes_in_duration_raises():
    with pytest.raises(
        InvalidMediaTypeError, match="минуты должны быть указаны цифрами"
    ):
        make_film(duration="aa:10")


def test_seconds_out_of_range_raises():
    with pytest.raises(InvalidMediaTypeError, match="от 0 до 59"):
        make_film(duration="2:60")


def test_zero_duration_raises():
    with pytest.raises(InvalidMediaTypeError, match="больше 0"):
        make_film(duration="0:00")


def test_add_and_get():
    catalog = MediaCatalog()
    book = make_book()
    catalog.add(book)

    assert book.id in catalog
    assert catalog.get(book.id) == book


def test_duplicate_id_raises():
    catalog = MediaCatalog()
    catalog.add(make_book())

    with pytest.raises(DuplicateIDError):
        catalog.add(make_book())


def test_remove():
    catalog = MediaCatalog()
    book = make_book()
    catalog.add(book)
    catalog.remove(book.id)

    assert book.id not in catalog
    assert len(catalog) == 0


def test_get_missing_id_raises():
    with pytest.raises(IDFoundError):
        MediaCatalog().get("missing")


def test_remove_missing_id_raises():
    with pytest.raises(IDFoundError):
        MediaCatalog().remove("missing")


def test_iteration_order():
    catalog = MediaCatalog()
    catalog.add(make_film())
    catalog.add(make_book())

    assert len(catalog) == 2
    assert [item.id for item in catalog] == ["film-1", "book-1"]
    assert [item.id for item in catalog] == ["film-1", "book-1"]


def test_search_by_name_ignores_case():
    catalog = MediaCatalog()
    book = make_book()
    film = make_film()
    catalog.add(book)
    catalog.add(film)

    assert catalog.find_by_name("ДЮНА") == [book, film]


def test_search_by_category():
    catalog = MediaCatalog()
    book = make_book()
    catalog.add(book)
    catalog.add(make_film())

    assert catalog.find_by_category("КНИГА") == [book]


def test_search_returns_a_separate_list():
    catalog = MediaCatalog()
    book = make_book()
    catalog.add(book)

    catalog.find_by_category("книга").clear()

    assert catalog.find_by_category("книга") == [book]


def test_search_missing_name_raises():
    with pytest.raises(NameFoundError):
        MediaCatalog().find_by_name("Незнакомое название")


def test_search_missing_category_raises():
    with pytest.raises(CategoryFoundError):
        MediaCatalog().find_by_category("аудиокнига")
