import sys
from argparse import ArgumentParser

from .models import MediaCatalog, MediaItem
from .storage import load_catalog, save_catalog
from .errors import CatalogError


def build() -> ArgumentParser:
    parser = ArgumentParser(prog="media_catalog",  description="Медиатека")
    parser.add_argument("--file", default="catalog.json", help="Путь к файлу каталога")

    subparser = parser.add_subparsers(dest="command", required=True)

    list_parser = subparser.add_parser("list", help="показать все записи")
    list_parser.set_defaults(handler=run_list)

    del_parser = subparser.add_parser("remove", help="удалениие записи по ID")
    del_parser.add_argument("id", help="ID записи")
    del_parser.set_defaults(handler=run_remove)

    get_parser = subparser.add_parser("get", help="найти запись по ID")
    get_parser.add_argument("id", help="ID записи")
    get_parser.set_defaults(handler=run_get)

    get_by_name_parser = subparser.add_parser("get-by-name", help="найти запись по названию")
    get_by_name_parser.add_argument("name")
    get_by_name_parser.set_defaults(handler=run_get_by_name)

    get_by_category_parser = subparser.add_parser("get-by-category", help="найти запись по категории")
    get_by_category_parser.add_argument("category")
    get_by_category_parser.set_defaults(handler=run_get_by_category)

    add_parser = subparser.add_parser("add", help="добавить запись")
    add_parser.add_argument("--id", required=True)
    add_parser.add_argument("--name", required=True)
    add_parser.add_argument("--year", required=True, type=int)
    add_parser.add_argument("--category", required=True)
    add_parser.add_argument("--creator", required=True)
    add_parser.add_argument("--genre", required=True)
    add_parser.add_argument("--duration", type=int)
    add_parser.set_defaults(handler=run_add)

    return parser

def print_item(item: MediaItem) -> None:
    print(f"\033[1;95m{item.id}:\033[0m {item.creator} — {item.name} ({item.year}, {item.category})")
    print(f"Жанр: {item.genre}")
    if item.duration is not None:
        print(f"Длительность: {item.duration} мин")
    
def run_list(args):
    catalog = load_catalog(args.file)
    for index, item in enumerate(catalog):
        if index > 0:
            print()
        print_item(item)

def run_remove(args):
    catalog = load_catalog(args.file)
    catalog.remove(args.id)
    save_catalog(catalog, args.file)
    print(f"\033[1;92mЗапись удалена:\033[0m {args.id}")

def run_get(args):
    catalog = load_catalog(args.file)
    print_item(catalog.get(args.id))

def run_get_by_name(args):
    catalog = load_catalog(args.file)
    for index, item in enumerate(catalog.find_by_name(args.name)):
        if index > 0:
            print()
        print_item(item)

def run_get_by_category(args):
    catalog = load_catalog(args.file)
    for index, item in enumerate(catalog.find_by_category(args.category)):
        if index > 0:
            print()
        print_item(item)

def run_add(args):
    item = MediaItem(
        id=args.id,
        name=args.name,
        year=args.year,
        category=args.category,
        creator=args.creator,
        genre=args.genre,
        duration=args.duration
    )
    try:
        catalog = load_catalog(args.file)
    except FileNotFoundError:
        catalog = MediaCatalog()

    catalog.add(item)
    save_catalog(catalog, args.file)
    print(f"\033[1;92mЗапись добавлена:\033[0m {item.id} - {item.name}")

def main(arg: list[str] | None = None) -> int:
    args = build().parse_args(arg)

    try:
        args.handler(args)
    except CatalogError as error:
        print(f"\033[1;91mОшибка: {error} \033[0m", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())