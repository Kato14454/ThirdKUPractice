"""Кодирование команд УВМ в машинный код (little-endian)."""

from src.isa import OPCODES

BYTE_ORDER = "little"


def encode_instruction(instruction):
    """Переводит команду из промежуточного представления в байты.

    Поля A, B, C помещаются в целое число по своим битовым позициям,
    затем число записывается в порядке байтов little-endian.

    Args:
        instruction: объект Instruction с полями A, B, C.

    Returns:
        Объект bytes длиной, равной размеру команды.
    """
    spec = OPCODES[instruction.a]
    value = instruction.a
    value |= instruction.b << spec.field_b.shift
    value |= instruction.c << spec.field_c.shift
    return value.to_bytes(spec.size, BYTE_ORDER)


def encode_program(program):
    """Кодирует программу: возвращает список байтов каждой команды."""
    return [encode_instruction(instruction) for instruction in program]


def format_bytes(code):
    """Возвращает байты команды в формате спецификации: 0x7E, 0x47."""
    return ", ".join(f"0x{byte:02X}" for byte in code)