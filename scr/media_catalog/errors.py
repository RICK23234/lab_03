class CatalogError(Exception):
    """Базовое исключение"""
    pass

class InvalidMediaTypeError(CatalogError):
    """Возникает при недопустимом поле в MediaItem"""
    pass

class DuplicateIDError(CatalogError):
    """Возникает когда пользователь пытается добавить запись с айди который есть в каталоге"""
    def __init__(self, id):
        super().__init__(f"ID {id} уже существует в каталоге")

class IDFoundError(CatalogError):
    """Возникает когда пользователь пытаестя получить запись по ID которого нет в каталоге"""
    def __init__(self, id):
        super().__init__(f"запись с ID {id} не найдена")

class NameFoundError(CatalogError):
    """Возникает когда пользователь пытаестя получить запись по имени которого нет в каталоге"""
    def __init__(self, name):
        super().__init__(f"запись с именем {name} не найдена")

class CategoryFoundError(CatalogError):
    """Возникает когда пользователь пытаестя получить запись по категории которой нет в каталоге"""
    def __init__(self, category):
        super().__init__(f"запись с категорией {category} не найдена")

class CorruptedFileError(CatalogError):
    pass

class UnsupportVersionFormat(CatalogError):
    pass