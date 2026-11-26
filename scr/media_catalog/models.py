from dataclasses import dataclass
from .errors import InvalidMediaTypeError, DuplicateIDError, NameFoundError, IDFoundError, CategoryFoundError
from _collections_abc import Iterator

@dataclass
class MediaItem:
    id: str
    name: str
    year: int
    category: str
    creator: str
    genre: str
    duration: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidMediaTypeError("ID должен быть не пустой строкой")
        
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidMediaTypeError("название должно быть не пустой строкой")
        
        if type(self.year) is not int or self.year <= 0:
            raise InvalidMediaTypeError("год должен быть положительным числом")
        
        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidMediaTypeError("категория должна быть не пустой строкой")

        if not isinstance(self.genre, str) or not self.genre.strip():
            raise InvalidMediaTypeError("жанр должен быть не пустой строкой")

        if not isinstance(self.creator, str) or not self.creator.strip():
            raise InvalidMediaTypeError("имя автора должно быть не пустой строкой")

        if self.category.strip().lower() == "книга":
            if self.duration is not None:
                raise InvalidMediaTypeError("у книги должна отсутствовать длительность")
        elif self.duration is None:
            raise InvalidMediaTypeError("для этой категории укажите длительность")
        elif type(self.duration) is not int or self.duration <= 0:
            raise InvalidMediaTypeError("длительность должна быть положительном числом")
        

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
            if item_category.casefold() == item.category.casefold():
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

