import os
import unittest

from src.asmlang import load_source, translate
from src.assembler import assemble, join_blocks
from src.interpreter import Interpreter
from src.memory import CodeMemory, DataMemory

PROGRAMS = os.path.join(os.path.dirname(__file__), "programs")

PAIRS = [(50, 70), (90, 70), (70, 70), (0, 0), (255, 1)]


def execute(items, size=512):
    memory = DataMemory(size)
    machine = Interpreter(CodeMemory(join_blocks(assemble(translate(items)))),
                          memory)
    machine.run()
    return machine


def compare(first, second):
    machine = execute([
        {"op": "load_const", "value": first, "dest": 10},
        {"op": "load_const", "value": second, "dest": 11},
        {"op": "load_const", "value": 50, "dest": 12},
        {"op": "binary_le", "left": 10, "right": 11, "result_ptr": 12},
    ])
    return machine.memory.read(50)


class BinaryLeTest(unittest.TestCase):
    def test_less_gives_one(self):
        self.assertEqual(compare(5, 9), 1)

    def test_equal_gives_one(self):
        self.assertEqual(compare(7, 7), 1)

    def test_greater_gives_zero(self):
        self.assertEqual(compare(9, 5), 0)

    def test_zero_operands(self):
        self.assertEqual(compare(0, 0), 1)

    def test_result_address_is_taken_from_memory(self):
        machine = execute([
            {"op": "load_const", "value": 1, "dest": 10},
            {"op": "load_const", "value": 2, "dest": 11},
            {"op": "load_const", "value": 300, "dest": 12},
            {"op": "binary_le", "left": 10, "right": 11, "result_ptr": 12},
        ])
        self.assertEqual(machine.memory.read(300), 1)
        self.assertEqual(machine.memory.read(12), 300)

    def test_operands_are_not_changed(self):
        machine = execute([
            {"op": "load_const", "value": 4, "dest": 10},
            {"op": "load_const", "value": 8, "dest": 11},
            {"op": "load_const", "value": 60, "dest": 12},
            {"op": "binary_le", "left": 10, "right": 11, "result_ptr": 12},
        ])
        self.assertEqual(machine.memory.read(10), 4)
        self.assertEqual(machine.memory.read(11), 8)


class AluProgramTest(unittest.TestCase):
    def setUp(self):
        path = os.path.join(PROGRAMS, "alu_le.json")
        self.machine = execute(load_source(path))

    def test_results_match_manual_comparison(self):
        expected = [int(first <= second) for first, second in PAIRS]
        values = [self.machine.memory.read(400 + index)
                  for index in range(len(PAIRS))]
        self.assertEqual(values, expected)

    def test_every_command_is_executed(self):
        self.assertEqual(self.machine.executed, 20)


if __name__ == "__main__":
    unittest.main()
