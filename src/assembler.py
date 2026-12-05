"""Ассемблер УВМ: разбор CSV и трансляция во внутреннее представление."""

import csv
from dataclasses import dataclass

from src.isa import COMMANDS

ROW_LENGTH = 3
MIN_OPERAND = 0
AUTO_BASE = 0


class AssemblerError(Exception):
    """Ошибка ассемблирования с указанием номера строки."""


@dataclass(frozen=True)
class Instruction:
    """Команда во внутреннем представлении: значения полей A, B, C."""

    a: int
    b: int
    c: int


def parse_operand(text, field, line_no):
    """Преобразует текст в значение поля и проверяет его диапазон.

    Args:
        text: строка с числом (десятичным, 0x..., 0b...).
        field: описание поля, в которое помещается значение.
        line_no: номер строки исходного файла для сообщений об ошибках.

    Returns:
        Целое значение операнда.

    Raises:
        AssemblerError: если это не число или оно не помещается в поле.
    """
    try:
        value = int(text.strip(), AUTO_BASE)
    except ValueError:
        raise AssemblerError(
            f"строка {line_no}: {text!r} не является числом"
        ) from None
    if value < MIN_OPERAND or value > field.max_value:
        raise AssemblerError(
            f"строка {line_no}: значение {value} не помещается в поле "
            f"{field.name} (допустимо {MIN_OPERAND}..{field.max_value})"
        )
    return value


def parse_row(row, line_no):
    """Преобразует строку CSV вида ``КОМАНДА,B,C`` в команду.

    Args:
        row: список ячеек строки CSV.
        line_no: номер строки исходного файла.

    Returns:
        Объект Instruction с полями A, B, C.

    Raises:
        AssemblerError: при неверном формате строки.
    """
    if len(row) != ROW_LENGTH:
        raise AssemblerError(
            f"строка {line_no}: ожидается {ROW_LENGTH} поля, "
            f"получено {len(row)}"
        )
    mnemonic = row[0].strip().upper()
    spec = COMMANDS.get(mnemonic)
    if spec is None:
        raise AssemblerError(
            f"строка {line_no}: неизвестная команда {row[0]!r}"
        )
    value_b = parse_operand(row[1], spec.field_b, line_no)
    value_c = parse_operand(row[2], spec.field_c, line_no)
    return Instruction(spec.opcode, value_b, value_c)


def assemble(lines):
    """Транслирует строки CSV-программы в список команд.

    Args:
        lines: итерируемый объект со строками исходного текста.

    Returns:
        Список объектов Instruction в порядке следования в программе.
    """
    program = []
    reader = csv.reader(lines)
    for row in reader:
        if not row:
            continue
        program.append(parse_row(row, reader.line_num))
    return program


def assemble_file(path):
    """Читает файл с программой и транслирует его в список команд."""
    with open(path, encoding="utf-8", newline="") as source:
        return assemble(source)


def format_instruction(instruction):
    """Возвращает команду в формате полей и значений: A=.., B=.., C=.."""
    return (
        f"A={instruction.a}, B={instruction.b}, C={instruction.c}"
    )