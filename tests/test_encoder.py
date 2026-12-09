"""Тесты машинного кода на примерах из спецификации УВМ."""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from src.asm import EXIT_OK, main
from src.assembler import Instruction, assemble_file
from src.encoder import encode_instruction, encode_program, format_bytes

SPEC_FILE = Path(__file__).parent / "data" / "spec_test.csv"

SPEC_CASES = (
    (Instruction(14, 119, 26), bytes([0x7E, 0x47, 0x03])),
    (Instruction(5, 893, 8), bytes([0xD5, 0x37, 0x00, 0x20])),
    (Instruction(11, 15, 737), bytes([0xFB, 0x84, 0x0B, 0x00])),
    (Instruction(7, 12, 29), bytes([0xC7, 0x74])),
)

SPEC_BINARY = b"".join(code for _, code in SPEC_CASES)


class EncoderTest(unittest.TestCase):
    """Проверка кодирования команд."""

    def test_spec_bytes(self):
        """Каждая команда кодируется в байты из спецификации."""
        for instruction, expected in SPEC_CASES:
            with self.subTest(instruction=instruction):
                self.assertEqual(
                    encode_instruction(instruction), expected
                )

    def test_format_bytes(self):
        """Байты выводятся в формате спецификации."""
        self.assertEqual(
            format_bytes(bytes([0x7E, 0x47, 0x03])), "0x7E, 0x47, 0x03"
        )

    def test_spec_file(self):
        """Файл на ассемблере даёт все байтовые тесты спецификации."""
        program = assemble_file(SPEC_FILE)
        self.assertEqual(b"".join(encode_program(program)), SPEC_BINARY)


class CliTest(unittest.TestCase):
    """Проверка работы консольного приложения."""

    def run_cli(self, *extra):
        """Запускает ассемблер и возвращает байты файла и вывод."""
        with tempfile.TemporaryDirectory() as folder:
            target = os.path.join(folder, "out.bin")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main([str(SPEC_FILE), target, *extra])
            with open(target, "rb") as result:
                data = result.read()
        self.assertEqual(code, EXIT_OK)
        return data, stdout.getvalue()

    def test_binary_file_and_count(self):
        """Бинарный файл совпадает со спецификацией, число команд 4."""
        data, output = self.run_cli()
        self.assertEqual(data, SPEC_BINARY)
        self.assertIn("Ассемблировано команд: 4", output)

    def test_test_mode_output(self):
        """В режиме --test байты выводятся построчно."""
        _, output = self.run_cli("--test")
        self.assertIn("0x7E, 0x47, 0x03", output)
        self.assertIn("0xD5, 0x37, 0x00, 0x20", output)
        self.assertIn("0xFB, 0x84, 0x0B, 0x00", output)
        self.assertIn("0xC7, 0x74", output)


if __name__ == "__main__":
    unittest.main()