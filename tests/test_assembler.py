"""Тесты ассемблера на примерах из спецификации УВМ."""

import unittest

from src.assembler import (
    AssemblerError,
    Instruction,
    assemble,
    format_instruction,
)

SPEC_CASES = (
    ("LOAD,119,26", Instruction(14, 119, 26), "A=14, B=119, C=26"),
    ("READ,893,8", Instruction(5, 893, 8), "A=5, B=893, C=8"),
    ("WRITE,15,737", Instruction(11, 15, 737), "A=11, B=15, C=737"),
    ("LE,12,29", Instruction(7, 12, 29), "A=7, B=12, C=29"),
)


class SpecExamplesTest(unittest.TestCase):
    """Проверка тестов, приведённых в спецификации УВМ."""

    def test_fields_match_spec(self):
        """Ассемблер выдаёт те же поля A, B, C, что и в спецификации."""
        for source, expected, _ in SPEC_CASES:
            with self.subTest(source=source):
                self.assertEqual(assemble([source]), [expected])

    def test_text_format(self):
        """Поля и значения выводятся в формате спецификации."""
        for _, instruction, text in SPEC_CASES:
            with self.subTest(text=text):
                self.assertEqual(format_instruction(instruction), text)

    def test_whole_program(self):
        """Программа из нескольких строк сохраняет порядок команд."""
        lines = [source for source, _, _ in SPEC_CASES]
        expected = [instr for _, instr, _ in SPEC_CASES]
        self.assertEqual(assemble(lines), expected)

    def test_blank_lines_are_skipped(self):
        """Пустые строки игнорируются."""
        self.assertEqual(
            assemble(["LE,12,29", "", "LE,12,29"]),
            [Instruction(7, 12, 29)] * 2,
        )


class ErrorsTest(unittest.TestCase):
    """Проверка диагностики ошибок."""

    def test_unknown_command(self):
        """Неизвестная команда вызывает ошибку."""
        with self.assertRaises(AssemblerError):
            assemble(["JUMP,1,2"])

    def test_wrong_field_count(self):
        """Неверное число полей вызывает ошибку."""
        with self.assertRaises(AssemblerError):
            assemble(["LOAD,1"])

    def test_not_a_number(self):
        """Нечисловой операнд вызывает ошибку."""
        with self.assertRaises(AssemblerError):
            assemble(["LOAD,abc,1"])

    def test_out_of_range(self):
        """Значение, не помещающееся в поле, вызывает ошибку."""
        with self.assertRaises(AssemblerError):
            assemble(["LOAD,512,0"])


if __name__ == "__main__":
    unittest.main()