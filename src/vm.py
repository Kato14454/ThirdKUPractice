"""Интерфейс командной строки интерпретатора УВМ."""

import argparse
import sys

from src.dump import write_dump
from src.errors import VmError
from src.machine import Machine

EXIT_OK = 0
EXIT_FAILURE = 1


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины"
    )
    parser.add_argument("program", help="путь к бинарному файлу программы")
    parser.add_argument("dump", help="путь к XML-файлу дампа памяти")
    parser.add_argument(
        "first", type=int, help="первый адрес памяти для дампа"
    )
    parser.add_argument(
        "last", type=int, help="последний адрес памяти для дампа"
    )
    return parser


def main(argv=None):
    """Точка входа: выполняет программу и сохраняет дамп памяти."""
    args = build_parser().parse_args(argv)
    machine = Machine()
    try:
        with open(args.program, "rb") as source:
            machine.load_program(source.read())
        machine.run()
        write_dump(args.dump, machine.memory, args.first, args.last)
    except (OSError, VmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    print(f"Выполнено команд: {machine.executed}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())