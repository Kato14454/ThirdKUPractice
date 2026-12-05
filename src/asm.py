"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys

from src.assembler import (
    AssemblerError,
    assemble_file,
    format_instruction,
)

EXIT_OK = 0
EXIT_FAILURE = 1


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 11)"
    )
    parser.add_argument("source", help="путь к исходному файлу (CSV)")
    parser.add_argument(
        "output", help="путь к двоичному файлу-результату"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим тестирования: вывести внутреннее представление",
    )
    return parser


def main(argv=None):
    """Точка входа: ассемблирует программу и при --test печатает поля."""
    args = build_parser().parse_args(argv)
    try:
        program = assemble_file(args.source)
    except (OSError, AssemblerError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    if args.test:
        for instruction in program:
            print(format_instruction(instruction))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())