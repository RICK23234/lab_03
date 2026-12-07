class CatalogError(Exception):
    """Базовое исключение"""
    pass


class InvalidMediaTypeError(CatalogError):
    """Возникает при недопустимом поле в MediaItem"""
    pass


class DuplicateIDError(CatalogError):
    """Запись с таким ID уже есть в каталоге."""
    def __init__(self, id):
        super().__init__(f"ID {id} уже существует в каталоге")


class IDFoundError(CatalogError):
    """В каталоге нет записи с указанным ID."""
    def __init__(self, id):
        super().__init__(f"запись с ID {id} не найдена")


class NameFoundError(CatalogError):
    """В каталоге нет записи с указанным именем."""
    def __init__(self, name):
        super().__init__(f"запись с именем {name} не найдена")


class CategoryFoundError(CatalogError):
    """В каталоге нет записей в указанной категории."""
    def __init__(self, category):
        super().__init__(f"запись с категорией {category} не найдена")


class CorruptedFileError(CatalogError):
    pass


class UnsupportVersionFormat(CatalogError):
    pass
