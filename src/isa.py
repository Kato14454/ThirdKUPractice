"""Спецификация учебной виртуальной машины (вариант 11)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    """Поле команды: имя, номер младшего бита и ширина в битах."""

    name: str
    shift: int
    width: int

    @property
    def max_value(self):
        """Максимальное значение, помещающееся в поле."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class CommandSpec:
    """Описание команды УВМ: код операции, размер и поля B и C."""

    mnemonic: str
    opcode: int
    size: int
    field_b: Field
    field_c: Field


OPCODE_WIDTH = 4
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1

COMMANDS = {
    "LOAD": CommandSpec(
        "LOAD", 14, 3, Field("B", 4, 9), Field("C", 13, 6)
    ),
    "READ": CommandSpec(
        "READ", 5, 4, Field("B", 4, 22), Field("C", 26, 6)
    ),
    "WRITE": CommandSpec(
        "WRITE", 11, 4, Field("B", 4, 6), Field("C", 10, 22)
    ),
    "LE": CommandSpec(
        "LE", 7, 2, Field("B", 4, 6), Field("C", 10, 6)
    ),
}

OPCODES = {spec.opcode: spec for spec in COMMANDS.values()}