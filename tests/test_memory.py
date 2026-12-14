import unittest

from src.errors import MachineError
from src.memory import CodeMemory, DataMemory


class DataMemoryTest(unittest.TestCase):
    def test_cells_start_with_zero(self):
        memory = DataMemory(16)
        self.assertEqual(memory.read(0), 0)
        self.assertEqual(memory.read(15), 0)

    def test_write_and_read(self):
        memory = DataMemory(16)
        memory.write(5, 123)
        self.assertEqual(memory.read(5), 123)

    def test_size_is_reported(self):
        self.assertEqual(len(DataMemory(32)), 32)

    def test_segment_returns_pairs(self):
        memory = DataMemory(16)
        memory.write(2, 7)
        self.assertEqual(memory.segment(1, 3), [(1, 0), (2, 7), (3, 0)])

    def test_read_outside_memory(self):
        memory = DataMemory(8)
        with self.assertRaises(MachineError):
            memory.read(8)

    def test_write_outside_memory(self):
        memory = DataMemory(8)
        with self.assertRaises(MachineError):
            memory.write(100, 1)

    def test_negative_address(self):
        memory = DataMemory(8)
        with self.assertRaises(MachineError):
            memory.read(-1)

    def test_reversed_segment(self):
        memory = DataMemory(8)
        with self.assertRaises(MachineError):
            memory.segment(5, 2)

    def test_empty_memory_is_rejected(self):
        with self.assertRaises(MachineError):
            DataMemory(0)


class CodeMemoryTest(unittest.TestCase):
    def test_size_matches_binary(self):
        code = CodeMemory(bytes([1, 2, 3]))
        self.assertEqual(len(code), 3)

    def test_data_is_preserved(self):
        code = CodeMemory(bytes([80, 0, 0]))
        self.assertEqual(code.data, bytes([80, 0, 0]))

    def test_memories_are_independent(self):
        code = CodeMemory(bytes([80]))
        memory = DataMemory(4)
        memory.write(0, 42)
        self.assertEqual(code.data, bytes([80]))
        self.assertEqual(len(memory), 4)


if __name__ == "__main__":
    unittest.main()
