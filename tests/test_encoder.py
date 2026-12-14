import os
import tempfile
import unittest

from src.asmlang import load_source, translate
from src.assembler import assemble, join_blocks, read_binary, write_binary
from src.errors import EncodeError
from src.isa import encode

PROGRAMS = os.path.join(os.path.dirname(__file__), "programs")

SPEC_BYTES = [
    [0x50, 0x55, 0x00, 0x00, 0x00, 0xC8, 0x02, 0x00, 0x00],
    [0xD6, 0x9B, 0xFF, 0x00, 0x00, 0xC0, 0x23, 0x00, 0x00, 0x00],
    [0xA0, 0x41, 0x01, 0x00, 0x00, 0x3A, 0x01, 0x00, 0x00],
    [0x16, 0x2F, 0x02, 0x00, 0x80, 0xD4, 0x00, 0x00, 0x00, 0xE4,
     0x00, 0x00, 0x00],
]


class SpecificationBytesTest(unittest.TestCase):
    def test_spec_program_matches_specification(self):
        path = os.path.join(PROGRAMS, "spec_tests.json")
        blocks = assemble(translate(load_source(path)))
        self.assertEqual([list(block) for block in blocks], SPEC_BYTES)

    def test_load_const_test_sequence(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": 85, "C": 712}
        self.assertEqual(list(encode(entry)), SPEC_BYTES[0])

    def test_read_mem_test_sequence(self):
        entry = {"mnemonic": "read_mem", "A": 214, "B": 27, "C": 1022,
                 "D": 286}
        self.assertEqual(list(encode(entry)), SPEC_BYTES[1])

    def test_write_mem_test_sequence(self):
        entry = {"mnemonic": "write_mem", "A": 160, "B": 321, "C": 628}
        self.assertEqual(list(encode(entry)), SPEC_BYTES[2])

    def test_binary_le_test_sequence(self):
        entry = {"mnemonic": "binary_le", "A": 22, "B": 559, "C": 425,
                 "D": 912}
        self.assertEqual(list(encode(entry)), SPEC_BYTES[3])


class CommandSizeTest(unittest.TestCase):
    def test_sizes_match_specification(self):
        sizes = [len(block) for block in SPEC_BYTES]
        self.assertEqual(sizes, [9, 10, 9, 13])

    def test_opcode_is_first_byte(self):
        entry = {"mnemonic": "write_mem", "A": 160, "B": 0, "C": 0}
        self.assertEqual(encode(entry)[0], 160)

    def test_zero_operands_give_opcode_only(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": 0, "C": 0}
        self.assertEqual(list(encode(entry)), [80] + [0] * 8)

    def test_maximal_operands_fill_command(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": 2 ** 32 - 1,
                 "C": 2 ** 31 - 1}
        block = encode(entry)
        self.assertEqual(len(block), 9)
        self.assertEqual(block[8], 0x7F)


class EncodeErrorTest(unittest.TestCase):
    def test_too_large_field(self):
        entry = {"mnemonic": "read_mem", "A": 214, "B": 64, "C": 1,
                 "D": 2}
        with self.assertRaises(EncodeError):
            encode(entry)

    def test_negative_field(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": -1, "C": 1}
        with self.assertRaises(EncodeError):
            encode(entry)


class BinaryFileTest(unittest.TestCase):
    def test_size_is_sum_of_commands(self):
        path = os.path.join(PROGRAMS, "spec_tests.json")
        blocks = assemble(translate(load_source(path)))
        data = join_blocks(blocks)
        self.assertEqual(len(data), 41)

    def test_write_and_read_back(self):
        handle, path = tempfile.mkstemp(suffix=".bin")
        os.close(handle)
        try:
            size = write_binary(path, bytes([1, 2, 3]))
            self.assertEqual(size, 3)
            self.assertEqual(read_binary(path), bytes([1, 2, 3]))
        finally:
            os.remove(path)

    def test_missing_binary(self):
        with self.assertRaises(EncodeError):
            read_binary(os.path.join(PROGRAMS, "no_such_file.bin"))

    def test_unwritable_path(self):
        with self.assertRaises(EncodeError):
            write_binary(os.path.join(PROGRAMS, "no_dir", "a.bin"),
                         bytes([1]))


if __name__ == "__main__":
    unittest.main()
