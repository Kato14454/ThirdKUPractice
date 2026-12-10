"""Дамп памяти УВМ в формате XML."""

from xml.etree.ElementTree import Element, ElementTree, SubElement, indent

from src.errors import VmError
from src.machine import MEMORY_SIZE

MIN_ADDRESS = 0


def check_range(first, last):
    """Проверяет диапазон адресов дампа (границы включаются)."""
    if first < MIN_ADDRESS or last >= MEMORY_SIZE:
        raise VmError(
            f"диапазон {first}..{last} выходит за пределы памяти "
            f"({MIN_ADDRESS}..{MEMORY_SIZE - 1})"
        )
    if first > last:
        raise VmError(
            f"начало диапазона {first} больше конца {last}"
        )


def build_dump(memory, first, last):
    """Строит XML-дерево с ячейками памяти от first до last."""
    check_range(first, last)
    root = Element("memory", first=str(first), last=str(last))
    for address in range(first, last + 1):
        cell = SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    indent(root)
    return ElementTree(root)


def write_dump(path, memory, first, last):
    """Сохраняет дамп памяти в XML-файл."""
    tree = build_dump(memory, first, last)
    tree.write(path, encoding="utf-8", xml_declaration=True)