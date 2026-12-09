"""Модель УВМ: объединённая память, регистры и цикл интерпретации."""

from src.decoder import fetch
from src.errors import VmError
from src.isa import COMMANDS

MEMORY_SIZE = 1 << 22
REGISTER_COUNT = 1 << 6
START_ADDRESS = 0


class Machine:
    """Учебная виртуальная машина.

    Память команд и память данных объединены: программа загружается
    в начало общего массива memory, а данные хранятся в тех же ячейках.
    Одна ячейка памяти хранит целое число; байты кода занимают по одной
    ячейке.

    Attributes:
        memory: объединённая память команд и данных.
        registers: регистры общего назначения.
        pc: адрес следующей команды.
        code_size: размер загруженной программы в байтах.
        executed: число выполненных команд.
    """

    def __init__(self):
        """Создаёт машину с нулевой памятью и нулевыми регистрами."""
        self.memory = [0] * MEMORY_SIZE
        self.registers = [0] * REGISTER_COUNT
        self.pc = START_ADDRESS
        self.code_size = 0
        self.executed = 0
        self.handlers = {
            COMMANDS["LOAD"].opcode: self.execute_load,
            COMMANDS["READ"].opcode: self.execute_read,
            COMMANDS["WRITE"].opcode: self.execute_write,
            COMMANDS["LE"].opcode: self.execute_le,
        }

    def load_program(self, code):
        """Загружает машинный код в начало памяти."""
        if len(code) > MEMORY_SIZE:
            raise VmError("программа не помещается в память")
        self.memory[:len(code)] = list(code)
        self.code_size = len(code)
        self.pc = START_ADDRESS

    def execute_load(self, instruction):
        """LOAD: записывает константу B в регистр C."""
        self.registers[instruction.c] = instruction.b

    def execute_read(self, instruction):
        """READ: читает память по адресу B в регистр C."""
        self.registers[instruction.c] = self.memory[instruction.b]

    def execute_write(self, instruction):
        """WRITE: записывает регистр B в память по адресу C."""
        self.memory[instruction.c] = self.registers[instruction.b]

    def execute_le(self, instruction):
        """LE: сравнивает значение в памяти с регистром (операция <=).

        Первый операнд: память по адресу из регистра B. Второй операнд:
        регистр C. Результат (1 или 0) записывается в память по тому же
        адресу, что и первый операнд.
        """
        address = self.registers[instruction.b]
        result = self.memory[address] <= self.registers[instruction.c]
        self.memory[address] = int(result)

    def execute(self, instruction):
        """Выполняет одну команду из внутреннего представления."""
        self.handlers[instruction.a](instruction)
        self.executed += 1

    def run(self):
        """Основной цикл: читает, декодирует и выполняет команды."""
        while self.pc < self.code_size:
            instruction, size = fetch(
                self.memory, self.pc, self.code_size
            )
            self.pc += size
            self.execute(instruction)