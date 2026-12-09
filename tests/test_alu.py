"""Тесты команды <= (LE) интерпретатора УВМ."""

import unittest
from pathlib import Path

from src.assembler import assemble_file
from src.encoder import encode_program
from src.machine import Machine
from tests.test_machine import run_lines

LE_FILE = Path(__file__).parent / "data" / "le_test.csv"
RESULT_ADDRESS = 200
CASES = (
    (5, 9, 1),
    (7, 7, 1),
    (9, 5, 0),
    (0, 0, 1),
    (0, 511, 1),
    (511, 0, 0),
)


def le_program(first, second):
    """Строит программу: память[200] = (first <= second)."""
    return [
        f"LOAD,{first},0",
        f"WRITE,0,{RESULT_ADDRESS}",
        f"LOAD,{RESULT_ADDRESS},1",
        f"LOAD,{second},2",
        "LE,1,2",
    ]


class LeCommandTest(unittest.TestCase):
    """Проверка вычислений команды <=."""

    def test_results(self):
        """Результат сравнения (1 или 0) сохраняется в память."""
        for first, second, expected in CASES:
            with self.subTest(first=first, second=second):
                machine = run_lines(le_program(first, second))
                self.assertEqual(
                    machine.memory[RESULT_ADDRESS], expected
                )

    def test_registers_unchanged(self):
        """LE не меняет регистры, меняется только память."""
        machine = run_lines(le_program(5, 9))
        self.assertEqual(machine.registers[1], RESULT_ADDRESS)
        self.assertEqual(machine.registers[2], 9)

    def test_le_file(self):
        """Программа из файла: три сравнения сохраняются в память."""
        code = b"".join(encode_program(assemble_file(LE_FILE)))
        machine = Machine()
        machine.load_program(code)
        machine.run()
        results = machine.memory[200:203]
        self.assertEqual(results, [1, 1, 0])
        self.assertEqual(machine.executed, 15)


if __name__ == "__main__":
    unittest.main()