import os
import unittest

from src.asmlang import load_source, translate
from src.assembler import assemble, join_blocks
from src.errors import BinaryError, MachineError
from src.interpreter import HANDLERS, Interpreter
from src.isa import INSTRUCTIONS, decode
from src.memory import CodeMemory, DataMemory

PROGRAMS = os.path.join(os.path.dirname(__file__), "programs")


def execute(code, size=512):
    memory = DataMemory(size)
    machine = Interpreter(CodeMemory(code), memory)
    machine.run()
    return machine


def build(items):
    return join_blocks(assemble(translate(items)))


class DecodeTest(unittest.TestCase):
    def test_decode_restores_fields(self):
        block = bytes([0xD6, 0x9B, 0xFF, 0x00, 0x00, 0xC0, 0x23, 0x00,
                       0x00, 0x00])
        entry, size = decode(block, 0)
        self.assertEqual(size, 10)
        self.assertEqual(entry, {"mnemonic": "read_mem", "A": 214,
                                 "B": 27, "C": 1022, "D": 286})

    def test_decode_follows_offset(self):
        code = build([{"op": "load_const", "value": 1, "dest": 2},
                      {"op": "write_mem", "source": 2, "dest": 3}])
        entry, _ = decode(code, 9)
        self.assertEqual(entry["mnemonic"], "write_mem")

    def test_unknown_opcode(self):
        with self.assertRaises(BinaryError):
            decode(bytes([7, 0, 0]), 0)

    def test_truncated_command(self):
        with self.assertRaises(BinaryError):
            decode(bytes([80, 0, 0]), 0)

    def test_offset_outside_binary(self):
        with self.assertRaises(BinaryError):
            decode(bytes([80]), 5)


class ExecutionTest(unittest.TestCase):
    def test_load_const_writes_cell(self):
        machine = execute(build([{"op": "load_const", "value": 85,
                                  "dest": 7}]))
        self.assertEqual(machine.memory.read(7), 85)

    def test_write_mem_copies_cell(self):
        machine = execute(build([
            {"op": "load_const", "value": 12, "dest": 4},
            {"op": "write_mem", "source": 4, "dest": 9},
        ]))
        self.assertEqual(machine.memory.read(9), 12)

    def test_read_mem_uses_pointer_and_offset(self):
        machine = execute(build([
            {"op": "load_const", "value": 50, "dest": 2},
            {"op": "load_const", "value": 33, "dest": 53},
            {"op": "read_mem", "offset": 3, "pointer": 2, "dest": 90},
        ]))
        self.assertEqual(machine.memory.read(90), 33)

    def test_counter_visits_every_command(self):
        machine = execute(build([
            {"op": "load_const", "value": 1, "dest": 1},
            {"op": "load_const", "value": 2, "dest": 2},
            {"op": "write_mem", "source": 2, "dest": 3},
        ]))
        self.assertEqual(machine.executed, 3)
        self.assertEqual(len(machine.trace), 3)

    def test_empty_binary_runs_without_commands(self):
        self.assertEqual(execute(b"").executed, 0)

    def test_address_outside_memory(self):
        with self.assertRaises(MachineError):
            execute(build([{"op": "load_const", "value": 1,
                            "dest": 1000}]), size=16)

    def test_every_specification_command_is_supported(self):
        self.assertEqual(sorted(HANDLERS), sorted(INSTRUCTIONS))

    def test_unknown_mnemonic_is_reported(self):
        memory = DataMemory(16)
        machine = Interpreter(CodeMemory(b""), memory)
        with self.assertRaises(MachineError):
            machine.execute_entry({"mnemonic": "unknown", "A": 0})


class CopyArrayTest(unittest.TestCase):
    def setUp(self):
        path = os.path.join(PROGRAMS, "copy_array.json")
        self.machine = execute(build(load_source(path)))

    def test_source_array_is_loaded(self):
        values = [self.machine.memory.read(100 + index)
                  for index in range(8)]
        self.assertEqual(values, [11, 22, 33, 44, 55, 66, 77, 88])

    def test_array_is_copied_by_read_mem(self):
        values = [self.machine.memory.read(200 + index)
                  for index in range(8)]
        self.assertEqual(values, [11, 22, 33, 44, 55, 66, 77, 88])

    def test_array_is_copied_by_write_mem(self):
        values = [self.machine.memory.read(300 + index)
                  for index in range(8)]
        self.assertEqual(values, [11, 22, 33, 44, 55, 66, 77, 88])

    def test_source_array_is_not_changed(self):
        self.assertEqual(self.machine.memory.read(100), 11)
        self.assertEqual(self.machine.memory.read(107), 88)


if __name__ == "__main__":
    unittest.main()
