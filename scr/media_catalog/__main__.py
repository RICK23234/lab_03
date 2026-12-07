import sys
from argparse import ArgumentParser
from uuid import uuid4

from .errors import CatalogError, InvalidMediaTypeError
from .models import MediaCatalog, MediaItem, ReadableItem, TimeBasedItem
from .storage import load_catalog, save_catalog


def build() -> ArgumentParser:
    parser = ArgumentParser(prog="media_catalog", description="Медиатека")
    parser.add_argument(
        "--file", default="catalog.json", help="Путь к файлу каталога"
    )

    subparser = parser.add_subparsers(dest="command", required=True)

    list_parser = subparser.add_parser("list", help="показать все записи")
    list_parser.set_defaults(handler=run_list)

    del_parser = subparser.add_parser("remove", help="удалениие записи по ID")
    del_parser.add_argument("id", help="ID записи")
    del_parser.set_defaults(handler=run_remove)

    get_parser = subparser.add_parser("get", help="найти запись по ID")
    get_parser.add_argument("id", help="ID записи")
    get_parser.set_defaults(handler=run_get)

    get_by_name_parser = subparser.add_parser(
        "get-by-name", help="найти запись по названию"
    )
    get_by_name_parser.add_argument("name")
    get_by_name_parser.set_defaults(handler=run_get_by_name)

    get_by_category_parser = subparser.add_parser(
        "get-by-category", help="найти запись по категории"
    )
    get_by_category_parser.add_argument("category")
    get_by_category_parser.set_defaults(handler=run_get_by_category)

    add_parser = subparser.add_parser("add", help="добавить запись")
    add_parser.add_argument("--type", required=True, help="тип записи")
    add_parser.add_argument(
        "--id", help="ID записи. Если пропустить, то создается автоматически"
    )
    add_parser.add_argument("--name", required=True)
    add_parser.add_argument("--year", required=True)
    add_parser.add_argument("--category", required=True)
    add_parser.add_argument("--creator", required=True)
    add_parser.add_argument("--genre", required=True)
    add_parser.add_argument("--duration")
    add_parser.add_argument("--pages")
    add_parser.set_defaults(handler=run_add)

    return parser


def print_item(item: ReadableItem | TimeBasedItem) -> None:
    print(
        f"\033[1;95m{item.id}:\033[0m {item.creator} — {item.name} "
        f"({item.year} год, {item.category})"
    )
    print(f"Жанр: {item.genre}")

    if isinstance(item, TimeBasedItem):
        parts = item.duration.split(":")
        output = []
        minutes = int(parts[-2])
        seconds = int(parts[-1])
        hours = int(parts[0]) if len(parts) == 3 else 0

        if hours:
            output.append(f"{hours} часов")
        if minutes:
            output.append(f"{minutes} минут")
        if seconds:
            output.append(f"{seconds} секунд")

        print(f"Длительность: {" ".join(output)}")

    if isinstance(item, ReadableItem):
        print(f"Количесвто страниц: {item.pages}")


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
    try:
        catalog = load_catalog(args.file)
    except FileNotFoundError:
        catalog = MediaCatalog()

    allowed_flags = {
        "static": (),
        "readble": ("--pages"),
        "timed": ("--duration"),
    }
    if args.type not in allowed_flags:
        raise InvalidMediaTypeError(
            f"такого типа записи {args.type} не существует. "
            "Только static, readble, timed"
        )
    vlaues = {"--pages": args.pages, "--duration": args.duration}
    additional = [
        flag
        for flag, value in vlaues.items()
        if value is not None and flag not in allowed_flags[args.type]
    ]
    if additional:
        raise InvalidMediaTypeError(
            f"для типа {args.type} не указывается {' '.join(additional)}"
        )

    item_id = args.id
    if args.id is None:
        item_id = uuid4().hex[:8]
        while item_id in catalog:
            item_id = uuid4().hex[:8]

    if args.type == "timed":
        item = TimeBasedItem(
            id=item_id,
            name=args.name,
            year=args.year,
            category=args.category,
            creator=args.creator,
            genre=args.genre,
            duration=args.duration
        )
    elif args.type == "readble":
        item = ReadableItem(
            id=item_id,
            name=args.name,
            year=args.year,
            category=args.category,
            creator=args.creator,
            genre=args.genre,
            pages=args.pages
        )
    elif args.type == "static":
        item = MediaItem(
            id=item_id,
            name=args.name,
            year=args.year,
            category=args.category,
            creator=args.creator,
            genre=args.genre,
        )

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
    except OSError:
        print(
            "\033[1;91mОшибка: не удалось открыть файл\033[0m",
            file=sys.stderr,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
