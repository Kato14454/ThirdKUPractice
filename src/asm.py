"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys

from src.assembler import AssemblerError, assemble_file
from src.encoder import encode_program, format_bytes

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
        help="режим тестирования: вывести машинный код в байтах",
    )
    return parser


def write_binary(path, chunks):
    """Записывает машинный код программы в двоичный файл."""
    with open(path, "wb") as output:
        for chunk in chunks:
            output.write(chunk)


def main(argv=None):
    """Точка входа: ассемблирует программу и записывает бинарный файл."""
    args = build_parser().parse_args(argv)
    try:
        program = assemble_file(args.source)
        chunks = encode_program(program)
        write_binary(args.output, chunks)
    except (OSError, AssemblerError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())