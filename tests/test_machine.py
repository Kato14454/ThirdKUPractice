"""Тесты интерпретатора УВМ."""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from xml.etree.ElementTree import parse

from src.assembler import assemble, assemble_file
from src.decoder import decode_bytes, fetch
from src.dump import build_dump
from src.encoder import encode_program
from src.errors import VmError
from src.isa import COMMANDS
from src.machine import Machine
from src.vm import EXIT_FAILURE, EXIT_OK, main

DATA_DIR = Path(__file__).parent / "data"
COPY_FILE = DATA_DIR / "copy_array.csv"
SOURCE_RANGE = range(100, 105)
TARGET_RANGE = range(105, 110)
ARRAY = [10, 20, 30, 40, 50]


def run_lines(lines):
    """Ассемблирует строки CSV, выполняет программу, возвращает машину."""
    code = b"".join(encode_program(assemble(lines)))
    machine = Machine()
    machine.load_program(code)
    machine.run()
    return machine


class DecoderTest(unittest.TestCase):
    """Проверка декодирования команд из спецификации."""

    def test_spec_bytes(self):
        """Байты из спецификации декодируются в поля A, B, C."""
        cases = (
            ("LOAD", [0x7E, 0x47, 0x03], (14, 119, 26)),
            ("READ", [0xD5, 0x37, 0x00, 0x20], (5, 893, 8)),
            ("WRITE", [0xFB, 0x84, 0x0B, 0x00], (11, 15, 737)),
            ("LE", [0xC7, 0x74], (7, 12, 29)),
        )
        for name, code, fields in cases:
            with self.subTest(command=name):
                instruction, size = fetch(code, 0, len(code))
                self.assertEqual(size, len(code))
                self.assertEqual(
                    (instruction.a, instruction.b, instruction.c), fields
                )

    def test_decode_bytes(self):
        """decode_bytes возвращает поля команды LOAD."""
        spec = COMMANDS["LOAD"]
        instruction = decode_bytes(bytes([0x7E, 0x47, 0x03]), spec)
        self.assertEqual(
            (instruction.b, instruction.c), (119, 26)
        )

    def test_unknown_opcode(self):
        """Неизвестный код операции вызывает ошибку."""
        with self.assertRaises(VmError):
            fetch([0x00], 0, 1)

    def test_truncated_command(self):
        """Обрезанная команда вызывает ошибку."""
        with self.assertRaises(VmError):
            fetch([0x7E, 0x47], 0, 2)


class CommandsTest(unittest.TestCase):
    """Проверка команд LOAD, READ, WRITE."""

    def test_load(self):
        """LOAD записывает константу в регистр."""
        machine = run_lines(["LOAD,119,26"])
        self.assertEqual(machine.registers[26], 119)

    def test_write_and_read(self):
        """WRITE пишет регистр в память, READ читает её в регистр."""
        machine = run_lines(
            ["LOAD,77,1", "WRITE,1,500", "READ,500,2"]
        )
        self.assertEqual(machine.memory[500], 77)
        self.assertEqual(machine.registers[2], 77)
        self.assertEqual(machine.executed, 3)

    def test_program_in_same_memory(self):
        """Код программы лежит в общей памяти с данными."""
        machine = run_lines(["LOAD,119,26"])
        self.assertEqual(machine.memory[:3], [0x7E, 0x47, 0x03])


class CopyArrayTest(unittest.TestCase):
    """Тестовая программа копирования массива."""

    def test_copy(self):
        """Массив копируется с адреса 100 на адрес 105."""
        code = b"".join(encode_program(assemble_file(COPY_FILE)))
        machine = Machine()
        machine.load_program(code)
        machine.run()
        self.assertEqual([machine.memory[a] for a in SOURCE_RANGE], ARRAY)
        self.assertEqual([machine.memory[a] for a in TARGET_RANGE], ARRAY)


class DumpTest(unittest.TestCase):
    """Проверка XML-дампа и консольного приложения."""

    def test_build_dump(self):
        """Дамп содержит ячейки заданного диапазона."""
        memory = list(range(10))
        root = build_dump(memory, 2, 4).getroot()
        cells = [(c.get("address"), c.text) for c in root]
        self.assertEqual(cells, [("2", "2"), ("3", "3"), ("4", "4")])

    def test_bad_range(self):
        """Неверный диапазон вызывает ошибку."""
        with self.assertRaises(VmError):
            build_dump([0] * 10, 5, 2)

    def run_cli(self, first, last):
        """Ассемблирует и выполняет copy_array.csv через CLI."""
        code = b"".join(encode_program(assemble_file(COPY_FILE)))
        with tempfile.TemporaryDirectory() as folder:
            program = os.path.join(folder, "out.bin")
            dump = os.path.join(folder, "dump.xml")
            with open(program, "wb") as target:
                target.write(code)
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                status = main([program, dump, str(first), str(last)])
            if status != EXIT_OK:
                return status, None, stdout.getvalue()
            root = parse(dump).getroot()
        return status, root, stdout.getvalue()

    def test_cli_dump(self):
        """CLI сохраняет XML-дамп с результатом копирования."""
        status, root, output = self.run_cli(100, 109)
        self.assertEqual(status, EXIT_OK)
        values = [int(cell.text) for cell in root]
        self.assertEqual(values, ARRAY + ARRAY)
        self.assertIn("Выполнено команд: 20", output)

    def test_cli_bad_range(self):
        """CLI сообщает об ошибке при неверном диапазоне."""
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            status, _, _ = self.run_cli(10, 5)
        self.assertEqual(status, EXIT_FAILURE)
        self.assertIn("Ошибка", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()