"""Тесты тестовой задачи: поэлементное <= над вектором и числом."""

import unittest
from pathlib import Path

from src.assembler import assemble_file
from src.dump import build_dump
from src.encoder import encode_program
from src.machine import Machine

EXAMPLES_DIR = Path(__file__).parent.parent / "examples"
SOURCE_ADDRESS = 300
TARGET_ADDRESS = 309
VECTOR_LENGTH = 9
COMMANDS_COUNT = 55

PROGRAMS = (
    ("vector_task.csv", [12, 53, 54, 7, 99, 52, 53, 200, 31], 53),
    ("vector_example_1.csv", [0, 1, 2, 3, 4, 5, 6, 7, 8], 8),
    ("vector_example_2.csv", [5, 15, 25, 35, 45, 55, 65, 75, 85], 45),
    (
        "vector_example_3.csv",
        [0, 511, 255, 256, 1, 510, 128, 127, 300],
        255,
    ),
)


def run_program(name):
    """Ассемблирует и выполняет программу из папки examples."""
    code = b"".join(encode_program(assemble_file(EXAMPLES_DIR / name)))
    machine = Machine()
    machine.load_program(code)
    machine.run()
    return machine


def read_vector(machine, address):
    """Читает из памяти вектор длины VECTOR_LENGTH с адреса address."""
    return machine.memory[address:address + VECTOR_LENGTH]


class VectorTaskTest(unittest.TestCase):
    """Проверка программ: результат в новом векторе, исходный цел."""

    def test_result_vector(self):
        """Новый вектор содержит результаты <= для каждого элемента."""
        for name, vector, number in PROGRAMS:
            with self.subTest(program=name):
                machine = run_program(name)
                expected = [int(item <= number) for item in vector]
                self.assertEqual(
                    read_vector(machine, TARGET_ADDRESS), expected
                )

    def test_source_vector_unchanged(self):
        """Исходный вектор после вычислений не изменяется."""
        for name, vector, _ in PROGRAMS:
            with self.subTest(program=name):
                machine = run_program(name)
                self.assertEqual(
                    read_vector(machine, SOURCE_ADDRESS), vector
                )

    def test_code_does_not_overlap_data(self):
        """Код программы не пересекается с областью данных."""
        for name, _, _ in PROGRAMS:
            with self.subTest(program=name):
                machine = run_program(name)
                self.assertLess(machine.code_size, SOURCE_ADDRESS)
                self.assertEqual(machine.executed, COMMANDS_COUNT)

    def test_task_dump(self):
        """Дамп памяти тестовой задачи содержит оба вектора."""
        machine = run_program("vector_task.csv")
        last = TARGET_ADDRESS + VECTOR_LENGTH - 1
        root = build_dump(machine.memory, SOURCE_ADDRESS, last).getroot()
        values = [int(cell.text) for cell in root]
        self.assertEqual(
            values,
            [12, 53, 54, 7, 99, 52, 53, 200, 31]
            + [1, 1, 0, 1, 0, 1, 1, 0, 1],
        )


if __name__ == "__main__":
    unittest.main()