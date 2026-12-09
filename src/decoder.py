"""Декодирование машинного кода УВМ во внутреннее представление."""

from src.assembler import Instruction
from src.errors import VmError
from src.isa import OPCODE_MASK, OPCODES

BYTE_ORDER = "little"


def extract_field(value, field):
    """Выделяет значение поля из числа, собранного из байтов команды."""
    return (value >> field.shift) & field.max_value


def decode_bytes(code, spec):
    """Переводит байты одной команды во внутреннее представление.

    Args:
        code: байты команды (не меньше spec.size).
        spec: описание команды из спецификации УВМ.

    Returns:
        Объект Instruction с полями A, B, C.
    """
    value = int.from_bytes(code[:spec.size], BYTE_ORDER)
    return Instruction(
        spec.opcode,
        extract_field(value, spec.field_b),
        extract_field(value, spec.field_c),
    )


def fetch(memory, address, limit):
    """Читает из памяти одну команду, начинающуюся с адреса address.

    Args:
        memory: объединённая память УВМ (список целых).
        address: адрес первого байта команды.
        limit: адрес, за которым заканчивается код программы.

    Returns:
        Пара (команда во внутреннем представлении, размер в байтах).

    Raises:
        VmError: если код операции неизвестен или команда повреждена.
    """
    opcode = memory[address] & OPCODE_MASK
    spec = OPCODES.get(opcode)
    if spec is None:
        raise VmError(
            f"адрес {address}: неизвестный код операции {opcode}"
        )
    end = address + spec.size
    if end > limit:
        raise VmError(
            f"адрес {address}: команда {spec.mnemonic} обрезана"
        )
    try:
        code = bytes(memory[address:end])
    except ValueError:
        raise VmError(
            f"адрес {address}: код команды повреждён"
        ) from None
    return decode_bytes(code, spec), spec.size