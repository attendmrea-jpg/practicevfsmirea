import os
import tempfile
import unittest
import xml.etree.ElementTree as etree

from src.dump import format_cells, parse_range, write_dump
from src.errors import MachineError


class RangeTest(unittest.TestCase):
    def test_dash_separator(self):
        self.assertEqual(parse_range("100-107"), (100, 107))

    def test_colon_separator(self):
        self.assertEqual(parse_range("0:15"), (0, 15))

    def test_single_address(self):
        self.assertEqual(parse_range("42"), (42, 42))

    def test_spaces_are_ignored(self):
        self.assertEqual(parse_range(" 1 - 4 "), (1, 4))

    def test_text_instead_of_number(self):
        with self.assertRaises(MachineError):
            parse_range("a-b")

    def test_too_many_parts(self):
        with self.assertRaises(MachineError):
            parse_range("1-2-3")


class DumpFileTest(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(suffix=".xml")
        os.close(handle)

    def tearDown(self):
        os.remove(self.path)

    def test_dump_contains_every_cell(self):
        cells = [(1, 10), (2, 20), (3, 30)]
        write_dump(self.path, cells, 1, 3)
        root = etree.parse(self.path).getroot()
        self.assertEqual(root.tag, "memory")
        self.assertEqual(len(root.findall("cell")), 3)

    def test_dump_keeps_addresses_and_values(self):
        write_dump(self.path, [(5, 227)], 5, 5)
        cell = etree.parse(self.path).getroot().find("cell")
        self.assertEqual(cell.get("address"), "5")
        self.assertEqual(cell.get("value"), "227")

    def test_dump_stores_range(self):
        write_dump(self.path, [(0, 0), (1, 0)], 0, 1)
        root = etree.parse(self.path).getroot()
        self.assertEqual(root.get("first"), "0")
        self.assertEqual(root.get("last"), "1")
        self.assertEqual(root.get("size"), "2")

    def test_declaration_is_written(self):
        write_dump(self.path, [(0, 0)], 0, 0)
        with open(self.path, encoding="utf-8") as stream:
            self.assertTrue(stream.readline().startswith("<?xml"))

    def test_unwritable_path(self):
        with self.assertRaises(MachineError):
            write_dump(os.path.join(self.path, "nested.xml"),
                       [(0, 0)], 0, 0)


class FormatCellsTest(unittest.TestCase):
    def test_cells_are_printed(self):
        self.assertEqual(format_cells([(1, 2), (3, 4)]),
                         ["[1] = 2", "[3] = 4"])


if __name__ == "__main__":
    unittest.main()
