import unittest

from src.report import (describe_layout, format_bytes, format_fields,
                        format_representation)


class FormatTest(unittest.TestCase):
    def test_fields_are_printed_in_order(self):
        entry = {"mnemonic": "read_mem", "A": 214, "B": 27, "C": 1022,
                 "D": 286}
        self.assertEqual(format_fields(entry),
                         "A=214, B=27, C=1022, D=286")

    def test_absent_letter_is_skipped(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": 85, "C": 712}
        self.assertEqual(format_fields(entry), "A=80, B=85, C=712")

    def test_numbered_representation(self):
        entry = {"mnemonic": "load_const", "A": 80, "B": 85, "C": 712}
        lines = format_representation([entry])
        self.assertEqual(lines, ["1. load_const: A=80, B=85, C=712"])

    def test_bytes_are_printed_as_in_specification(self):
        self.assertEqual(format_bytes(bytes([0x50, 0x55, 0x00])),
                         "0x50, 0x55, 0x00")

    def test_layout_mentions_sizes(self):
        text = describe_layout("binary_le")
        self.assertIn("13 байт", text)
        self.assertIn("биты 70-100", text)


if __name__ == "__main__":
    unittest.main()
