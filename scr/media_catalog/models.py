from _collections_abc import Iterator
from dataclasses import dataclass

from .errors import (
    CategoryFoundError,
    DuplicateIDError,
    IDFoundError,
    InvalidMediaTypeError,
    NameFoundError,
)


@dataclass
class MediaItem:
    id: str
    name: str
    year: str
    category: str
    creator: str
    genre: str

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidMediaTypeError("ID должен быть не пустой строкой")

        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidMediaTypeError(
                "название должно быть не пустой строкой"
            )

        if (
            not isinstance(self.year, str)
            or not self.year.isdecimal()
            or int(self.year) == 0
        ):
            raise InvalidMediaTypeError(
                "год должен быть целым положительным числом"
            )

        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidMediaTypeError(
                "категория должна быть не пустой строкой"
            )

        if not isinstance(self.genre, str) or not self.genre.strip():
            raise InvalidMediaTypeError("жанр должен быть не пустой строкой")

        if not isinstance(self.creator, str) or not self.creator.strip():
            raise InvalidMediaTypeError(
                "имя автора должно быть не пустой строкой"
            )


@dataclass
class TimeBasedItem(MediaItem):
    duration: str

    def __post_init__(self) -> None:
        super().__post_init__()

        if not isinstance(self.duration, str):
            raise InvalidMediaTypeError(
                "укажите длительность в минутах или в формате ММ:СС/ЧЧ:ММ:СС"
            )

        value = self.duration.strip()
        if value.isdecimal():
            value = f"{value}:00"

        parts = value.split(":")
        if len(parts) not in (2, 3):
            raise InvalidMediaTypeError(
                "укажите длительность в минутах или в формате ММ:СС/ЧЧ:ММ:СС"
            )

        have_hours = len(parts) == 3

        names = (
            ("часы", "минуты", "секунды")
            if have_hours
            else ("минуты", "секунды")
        )

        for index, part in enumerate(parts):
            if not part.isdecimal():
                raise InvalidMediaTypeError(
                    f"{names[index]} должны быть указаны цифрами"
                )

        if len(parts[-1]) != 2 or (have_hours and len(parts[1]) != 2):
            raise InvalidMediaTypeError(
                "укажите длительность в минутах или в формате ММ:СС/ЧЧ:ММ:СС"
            )

        numbers = [int(part) for part in parts]
        minutes, seconds = numbers[-2], numbers[-1]

        if seconds >= 60 or (have_hours and minutes >= 60):
            raise InvalidMediaTypeError(
                "минтуты и секунды могуть быть только в интервале от 0 до 59"
            )

        if not any(numbers):
            raise InvalidMediaTypeError("длительность должна быть больше 0")

        self.duration = value


@dataclass
class ReadableItem(MediaItem):
    pages: str

    def __post_init__(self) -> None:
        super().__post_init__()

        if (
            not isinstance(self.pages, str)
            or not self.pages.isdecimal()
            or int(self.pages) == 0
        ):
            raise InvalidMediaTypeError(
                "количество страниц должно быть целым неотрицательным числом"
            )


class MediaCatalog:
    def __init__(self) -> None:
        self._items: dict[str, MediaItem] = {}

    def add(self, item: MediaItem) -> None:
        if item.id in self._items:
            raise DuplicateIDError(item.id)
        self._items[item.id] = item

    def get(self, item_id: str) -> MediaItem:
        if item_id not in self._items:
            raise IDFoundError(item_id)
        return self._items[item_id]

    def remove(self, item_id: str) -> None:
        if item_id not in self._items:
            raise IDFoundError(item_id)
        del self._items[item_id]

    def find_by_name(self, item_name: str) -> list[MediaItem]:
        result = []
        for item in self._items.values():
            if item_name.casefold() == item.name.casefold():
                result.append(item)

        if not result:
            raise NameFoundError(item_name)

        return result

    def find_by_category(self, item_category: str) -> list[MediaItem]:
        result = []
        for item in self._items.values():
            if item_category.lower() == item.category.lower():
                result.append(item)

        if not result:
            raise CategoryFoundError(item_category)

        return result

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    def __iter__(self) -> Iterator[MediaItem]:
        return iter(self._items.values())
